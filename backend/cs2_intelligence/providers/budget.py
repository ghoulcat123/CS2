"""Durable reservations before HTTP. A crash may overcount, never silently refund."""

from datetime import timedelta
from uuid import uuid4

from sqlalchemy import insert, select, update

from cs2_intelligence.providers.collection_store import accounts, aware, requests

ALLOCATIONS = {"baseline": 120, "detail": 150, "correction": 100, "backfill": 80, "reserve": 50}


class Deferred(ValueError):
    def __init__(self, code, until=None):
        super().__init__(code)
        self.until = until


class Budget:
    def __init__(self, engine, account_id, now, *, spacing=6.1):
        self.engine, self.account_id, self.now, self.spacing = engine, account_id, now, spacing

    def configure(self, provider, remaining, reset_at, allocations=None):
        allocations = allocations or ALLOCATIONS
        if set(allocations) != set(ALLOCATIONS) or any(
            type(v) is not int or v < 0 for v in allocations.values()
        ):
            raise ValueError("invalid_allocations")
        capacity = sum(allocations.values())
        now = self.now()
        if (
            now.tzinfo is None
            or reset_at.tzinfo is None
            or not now < reset_at <= now + timedelta(days=31)
        ):
            raise ValueError("invalid_quota_period")
        if type(remaining) is not int or not 0 <= remaining <= capacity:
            raise ValueError("invalid_quota_remaining")
        with self.engine.begin() as conn:
            # Deliberately no upsert: never reset usage by running setup again.
            conn.execute(
                insert(accounts).values(
                    id=self.account_id,
                    provider=provider,
                    capacity=capacity,
                    remaining=remaining,
                    reset_at=reset_at,
                    allocations=allocations,
                    used={},
                    last_clock=now,
                    not_before=now,
                    suspended=False,
                )
            )

    def reserve(self, bucket, cost=1, *, provider="cito"):
        now = self.now()
        health = bucket == "health" and cost == 0
        if now.tzinfo is None or (
            not health and (bucket not in ALLOCATIONS or bucket == "reserve" or cost != 1)
        ):
            raise ValueError("invalid_reservation")
        with self.engine.begin() as conn:
            row = (
                conn.execute(
                    select(accounts).where(accounts.c.id == self.account_id).with_for_update()
                )
                .mappings()
                .first()
            )
            if row is None:
                raise Deferred("quota_not_configured")
            if row["provider"] != provider:
                raise Deferred("quota_provider_mismatch")
            if row["suspended"]:
                raise Deferred("account_suspended")
            if now < aware(row["last_clock"]):
                raise Deferred("clock_moved_backwards", aware(row["last_clock"]))
            if not health and now >= aware(row["reset_at"]):
                # Need authenticated health confirmation. Never guess a calendar reset.
                raise Deferred("quota_reset_confirmation_required")
            if now < aware(row["not_before"]):
                raise Deferred("account_rate_wait", aware(row["not_before"]))
            used = dict(row["used"])
            if not health and used.get(bucket, 0) + cost > row["allocations"][bucket]:
                raise Deferred("allocation_exhausted", aware(row["reset_at"]))
            if not health and row["remaining"] - cost < row["allocations"]["reserve"]:
                raise Deferred("safety_reserve_protected", aware(row["reset_at"]))
            used[bucket] = used.get(bucket, 0) + cost
            reservation = uuid4().hex
            conn.execute(
                update(accounts)
                .where(accounts.c.id == self.account_id)
                .values(
                    remaining=row["remaining"] - cost,
                    used=used,
                    last_clock=now,
                    not_before=now + timedelta(seconds=self.spacing),
                )
            )
            conn.execute(
                insert(requests).values(
                    id=reservation,
                    account_id=self.account_id,
                    bucket=bucket,
                    reserved_at=now,
                    cost=cost,
                    settled=False,
                )
            )
            return reservation

    def settle(self, reservation, status, headers, *, unchanged=False, error=None):
        with self.engine.begin() as conn:
            account = (
                conn.execute(
                    select(accounts).where(accounts.c.id == self.account_id).with_for_update()
                )
                .mappings()
                .one()
            )
            request = (
                conn.execute(
                    select(requests)
                    .where(requests.c.id == reservation, requests.c.account_id == self.account_id)
                    .with_for_update()
                )
                .mappings()
                .one()
            )
            if request["settled"]:
                return
            remaining, used = account["remaining"], dict(account["used"])
            # Only a supported 304 with verified cache can refund its own reservation.
            if unchanged and status == 304:
                remaining = min(account["capacity"], remaining + request["cost"])
                used[request["bucket"]] = max(0, used[request["bucket"]] - request["cost"])
            advertised = headers.get("x-ratelimit-monthly-remaining")
            if advertised is not None and advertised.isdecimal():
                remaining = min(remaining, int(advertised))
            values = dict(remaining=remaining, used=used)
            if status in (401, 403):
                values.update(suspended=True, reason="access_denied_review_required")
            conn.execute(update(accounts).where(accounts.c.id == self.account_id).values(**values))
            conn.execute(
                update(requests)
                .where(requests.c.id == reservation)
                .values(settled=True, http_status=status, error=error)
            )

    def defer(self, until, reason):
        with self.engine.begin() as conn:
            row = (
                conn.execute(
                    select(accounts).where(accounts.c.id == self.account_id).with_for_update()
                )
                .mappings()
                .one()
            )
            conn.execute(
                update(accounts)
                .where(accounts.c.id == self.account_id)
                .values(not_before=max(until, aware(row["not_before"])), reason=reason)
            )

    def confirm_reset(self, remaining, reset_at):
        """Only caller-validated authenticated /health headers may invoke this."""
        now = self.now()
        with self.engine.begin() as conn:
            row = (
                conn.execute(
                    select(accounts).where(accounts.c.id == self.account_id).with_for_update()
                )
                .mappings()
                .one()
            )
            if row["suspended"] or now < aware(row["last_clock"]):
                raise Deferred("account_or_clock_blocked")
            if not 0 <= remaining <= row["capacity"] or not now < reset_at <= now + timedelta(
                days=31
            ):
                raise ValueError("invalid_quota_confirmation")
            new_period = now >= aware(row["reset_at"]) and reset_at > aware(row["reset_at"])
            conn.execute(
                update(accounts)
                .where(accounts.c.id == self.account_id)
                .values(
                    remaining=remaining if new_period else min(remaining, row["remaining"]),
                    used={} if new_period else row["used"],
                    reset_at=reset_at,
                    last_clock=now,
                )
            )
