#!/usr/bin/env python3
"""Gold SQL validation for the 480 base questions (each shared by 4 phrasings).

(1) executability and shape: every Gold query runs, returns rows, is not all-NULL; the 4 phrasings of a base
    question share exactly one Gold query; LIMIT queries have no tie at the cut-off (else the answer is arbitrary);
(2) independent recomputation in Python of a sample of moderate/hard answers on the main database;
(3) deliberately constructed tiny datasets exposing edge cases (ties, zero-count LEFT JOIN, anti-joins,
    join multiplication, relational division, NULL handling).
Runs on the NORMAL schema; validation/test_variants.py checks the mixed/cryptic Gold queries against these results.
Usage: python validation/test_gold.py [--db databases/cargo_normal.db]"""
import argparse, collections, json, os, re, sqlite3, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALL = json.load(open(os.path.join(ROOT, "questions", "questions_normal.json"), encoding="utf-8"))
GOLD = {}
for q in ALL:
    GOLD.setdefault(q["base_id"], set()).add(q["gold_sql"])
fails = []


def check(label, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {label} {detail if not ok else ''}")
    if not ok:
        fails.append(label)


def run(con, base_id):
    return con.execute(next(iter(GOLD[base_id]))).fetchall()


# ------------------------------------------------------------------ 1. executability + sanity
def layer1(con):
    print("== 1. Executability, sanity and tie safety ==")
    per_diff = collections.Counter(b[0] for b in GOLD)
    check(f"{len(ALL)} questions = {len(GOLD)} base questions x 4 styles, same number of bases per difficulty",
          len(ALL) == 4 * len(GOLD) and len(set(per_diff.values())) == 1
          and all(len([q for q in ALL if q["base_id"] == b]) == 4 for b in GOLD))
    check("the 4 phrasings of each base question share one Gold query", all(len(s) == 1 for s in GOLD.values()))
    for b in sorted(GOLD):
        sql = next(iter(GOLD[b]))
        rows = con.execute(sql).fetchall()
        ok = bool(rows) and any(v is not None for r in rows for v in r)
        tie = ""
        m = re.search(r"LIMIT (\d+)\s*;?\s*$", sql)
        if m:
            n = int(m.group(1))
            full = con.execute(sql[:m.start()]).fetchall()
            if len(full) > n and full[n - 1][-1] == full[n][-1]:
                ok, tie = False, f"tie at LIMIT {n}: {full[n - 1]} / {full[n]}"
        check(f"{b} runs, non-empty, not all-NULL, no tie at cut-off", ok, f"rows={len(rows)} {tie}")


# ------------------------------------------------------------------ 2. independent recomputation
def layer2(con):
    print("\n== 2. Independent recomputation in Python ==")
    q = lambda s: con.execute(s).fetchall()
    # M01 fleet per airline incl. zero
    n = collections.Counter(a for (a,) in q("SELECT airline_id FROM aircraft"))
    exp = sorted(((nm, n[i]) for i, nm in q("SELECT airline_id, name FROM airlines")), key=lambda r: (-r[1], r[0]))
    check("M01 matches Python", run(con, "M01") == exp)
    # M22 days to pay per method
    inv = dict(q("SELECT invoice_id, issued_date FROM invoices"))
    import datetime as dt
    d = lambda s: dt.date.fromisoformat(s)
    agg = collections.defaultdict(list)
    for iid, m, pd in q("SELECT invoice_id, method, payment_date FROM payments"):
        agg[m].append((d(pd) - d(inv[iid])).days)
    check("M22 matches Python", run(con, "M22") == [(m, round(sum(v) / len(v), 1)) for m, v in sorted(agg.items())])
    # H06 revenue share > 4 %
    rev = collections.defaultdict(float)
    for cid, amt in q("SELECT s.customer_id, i.amount_usd FROM invoices i JOIN shipments s USING(shipment_id)"):
        rev[cid] += amt
    tot = sum(rev.values())
    names = dict(q("SELECT customer_id, name FROM customers"))
    exp = sorted(((names[c], round(r, 2), round(100 * r / tot, 2)) for c, r in rev.items() if 100 * r / tot > 4), key=lambda x: -x[2])
    got = run(con, "H06")
    check("H06 matches Python (tolerance 0.02)", len(got) == len(exp) and all(g[0] == e[0] and abs(g[1] - e[1]) < 0.02 and g[2] == e[2] for g, e in zip(got, exp)))
    # H08 half-full flights (volume summed per flight before comparing)
    vol = collections.defaultdict(float)
    for fid, v in q("SELECT fc.flight_id, s.total_volume_m3 FROM flight_cargo fc JOIN shipments s USING(shipment_id)"):
        vol[fid] += v
    cnt = collections.Counter()
    for fid, model, cap in q("""SELECT f.flight_id, t.model, t.max_volume_m3 FROM flights f JOIN aircraft a USING(aircraft_id)
                                JOIN aircraft_types t USING(type_id) WHERE f.status = 'completed'"""):
        if vol.get(fid, 0) > 0.5 * cap:
            cnt[model] += 1
    check("H08 matches Python", run(con, "H08") == sorted(cnt.items()))
    # H09 aircraft that visited every hub
    hubs = {i for (i,) in q("SELECT airport_id FROM airports WHERE is_cargo_hub = 1")}
    seen = collections.defaultdict(set)
    for tail, dst in q("SELECT a.tail_number, f.destination_airport_id FROM flights f JOIN aircraft a USING(aircraft_id) WHERE f.status = 'completed'"):
        seen[tail].add(dst)
    check("H09 matches Python", run(con, "H09") == sorted((t,) for t, s in seen.items() if hubs <= s))
    # H31 incidents + approved claims per customer (LEFT JOIN, zero when no claim)
    claims = {i: (st, a) for i, st, a in q("SELECT incident_id, status, approved_amount_usd FROM insurance_claims")}
    per = collections.defaultdict(lambda: [0, 0.0])
    for iid, cid in q("SELECT i.incident_id, s.customer_id FROM incidents i JOIN flight_cargo fc USING(flight_cargo_id) JOIN shipments s USING(shipment_id)"):
        per[cid][0] += 1
        st, a = claims.get(iid, (None, None))
        if st in ("approved", "paid"):
            per[cid][1] += a
    exp = sorted(((c, names[c], k, round(v, 2)) for c, (k, v) in per.items() if k >= 4), key=lambda r: (-r[2], r[0]))
    got = run(con, "H31")
    check("H31 matches Python (tolerance 0.02)", [g[:2] for g in got] == [(e[1], e[2]) for e in exp] and all(abs(g[2] - e[3]) < 0.02 for g, e in zip(got, exp)))
    # H38 cumulative share ends at 100 %
    check("H38 cumulative share reaches 100%", run(con, "H38")[-1][-1] == 100.0)
    # H03 running total equals total invoiced in 2025
    tot25 = q("SELECT ROUND(SUM(amount_usd), 2) FROM invoices WHERE issued_date LIKE '2025%'")[0][0]
    check("H03 running total ends at the 2025 total", abs(run(con, "H03")[-1][-1] - tot25) < 0.02)
    # M47 customers without shipments (anti-join)
    shippers = {c for (c,) in q("SELECT customer_id FROM shipments")}
    check("M47 matches Python", run(con, "M47") == sorted((n,) for c, n in names.items() if c not in shippers))
    # H46 open balance: payments summed per invoice before the join
    paid = collections.defaultdict(float)
    for iid, a in q("SELECT invoice_id, amount_usd FROM payments"):
        paid[iid] += a
    bal = collections.defaultdict(float)
    for iid, amt, cid in q("""SELECT i.invoice_id, i.amount_usd, s.customer_id FROM invoices i JOIN shipments s USING(shipment_id)
                              WHERE i.status IN ('unpaid', 'partially_paid')"""):
        bal[cid] += amt - paid[iid]
    exp = sorted(((names[c], round(v, 2)) for c, v in bal.items()), key=lambda r: -r[1])[:5]
    got = run(con, "H46")
    check("H46 matches Python (tolerance 0.02)", [g[0] for g in got] == [e[0] for e in exp] and all(abs(g[1] - e[1]) < 0.02 for g, e in zip(got, exp)))
    # H52 median chargeable weight per service level
    w = collections.defaultdict(list)
    for lvl, kg in q("SELECT service_level, chargeable_weight_kg FROM shipments WHERE status = 'delivered'"):
        w[lvl].append(kg)
    def median(v):
        v = sorted(v); n = len(v)
        return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    exp = [(k, median(v)) for k, v in sorted(w.items())]
    got = run(con, "H52")
    check("H52 matches Python (tolerance 0.051, SQLite rounds halves up)",
          [g[0] for g in got] == [e[0] for e in exp] and all(abs(g[1] - e[1]) <= 0.051 for g, e in zip(got, exp)))
    # H58 ageing buckets cover every invoice that is not paid
    tot = q("SELECT COUNT(*), ROUND(SUM(amount_usd), 2) FROM invoices WHERE status <> 'paid'")[0]
    got = run(con, "H58")
    check("H58 buckets add up to all invoices not paid", sum(r[1] for r in got) == tot[0] and abs(sum(r[2] for r in got) - tot[1]) < 0.05)
    # H74 zero-filled months: 12 rows that add up to all weather cancellations
    n = q("SELECT COUNT(*) FROM flights WHERE cancellation_reason = 'weather'")[0][0]
    got = run(con, "H74")
    check("H74 has 12 months summing to all weather cancellations", len(got) == 12 and sum(r[1] for r in got) == n)
    # H75 longest run of consecutive flying days per aircraft
    days = collections.defaultdict(set)
    for tail, d0 in q("""SELECT a.tail_number, date(f.actual_departure) FROM flights f JOIN aircraft a USING(aircraft_id)
                         WHERE f.status = 'completed'"""):
        days[tail].add(dt.date.fromisoformat(d0))
    best = {}
    for tail, s in days.items():
        b = 0
        for x in s:
            if x - dt.timedelta(days=1) not in s:
                k = 1
                while x + dt.timedelta(days=k) in s:
                    k += 1
                b = max(b, k)
        best[tail] = b
    check("H75 matches Python", run(con, "H75") == sorted(((t, b) for t, b in best.items() if b >= 3), key=lambda r: (-r[1], r[0])))
    # M81 warehouses per airport incl. zero (LEFT JOIN)
    wh_cnt = collections.Counter(aid for (aid,) in q("SELECT airport_id FROM warehouses"))
    exp_m81 = sorted(((code, wh_cnt[aid]) for aid, code in q("SELECT airport_id, iata_code FROM airports")), key=lambda r: (-r[1], r[0]))
    check("M81 matches Python", run(con, "M81") == exp_m81)
    # M85 airports with no DG warehouse space (anti-join)
    dg_ap = {aid for (aid,) in q("SELECT airport_id FROM warehouses WHERE has_dg_area = 1")}
    exp_m85 = sorted((code,) for aid, code in q("SELECT airport_id, iata_code FROM airports") if aid not in dg_ap)
    check("M85 matches Python", run(con, "M85") == exp_m85)
    # H103 fuel supplier cumulative share ends at 100.0 %
    got_h103 = run(con, "H103")
    check("H103 cumulative share reaches 100%", got_h103[-1][-1] == 100.0)
    # H110 anti-fanout maintenance vs fuel spend per airline
    ac_airline = dict(q("SELECT aircraft_id, airline_id FROM aircraft"))
    maint_al = collections.defaultdict(float)
    for aid, p, l in q("SELECT aircraft_id, parts_cost_usd, labor_cost_usd FROM maintenance_records WHERE status = 'completed'"):
        maint_al[ac_airline[aid]] += p + l
    fuel_al = collections.defaultdict(float)
    fl_ac = dict(q("SELECT flight_id, aircraft_id FROM flights"))
    for fid, cost in q("SELECT flight_id, total_cost_usd FROM fuel_uplifts"):
        fuel_al[ac_airline[fl_ac[fid]]] += cost
    al_names = sorted(q("SELECT airline_id, name FROM airlines"), key=lambda r: r[1])
    got_h110 = run(con, "H110")
    check("H110 matches Python (tolerance 0.02)",
          [r[0] for r in got_h110] == [nm for _, nm in al_names]
          and all(abs(g[1] - round(maint_al[aid], 2)) < 0.02 and abs(g[2] - round(fuel_al[aid], 2)) < 0.02
                  for g, (aid, _) in zip(got_h110, al_names)))
    # H116 open invoice balance per loyalty tier (anti-fanout payments)
    cust_tier = dict(q("SELECT customer_id, loyalty_tier FROM customers"))
    tier_bal = collections.defaultdict(float)
    for iid, amt, cid in q("""SELECT i.invoice_id, i.amount_usd, s.customer_id
                              FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id
                              WHERE i.status IN ('unpaid', 'partially_paid')"""):
        tier_bal[cust_tier[cid]] += amt - paid[iid]
    exp_h116 = sorted(((t, round(v, 2)) for t, v in tier_bal.items()), key=lambda r: (-r[1], r[0]))
    got_h116 = run(con, "H116")
    check("H116 matches Python (tolerance 0.05)",
          [g[0] for g in got_h116] == [e[0] for e in exp_h116]
          and all(abs(g[2] - e[1]) < 0.05 for g, e in zip(got_h116, exp_h116)))
    # H119 median actual weight per customer type
    cust_type = dict(q("SELECT customer_id, customer_type FROM customers"))
    wt = collections.defaultdict(list)
    for cid, kg in q("SELECT customer_id, total_weight_kg FROM shipments WHERE status = 'delivered'"):
        wt[cust_type[cid]].append(kg)
    exp_h119 = [(k, median(v)) for k, v in sorted(wt.items())]
    got_h119 = run(con, "H119")
    check("H119 matches Python (tolerance 0.051)",
          [g[0] for g in got_h119] == [e[0] for e in exp_h119]
          and all(abs(g[1] - e[1]) <= 0.051 for g, e in zip(got_h119, exp_h119)))
    # H141 recursive 12-month reconciled collections running total equals all reconciled payments
    tot_rec = q("SELECT ROUND(SUM(amount_usd), 2) FROM payments WHERE is_reconciled = 1")[0][0]
    got_h141 = run(con, "H141")
    check("H141 has 12 months ending at total reconciled payments", len(got_h141) == 12 and abs(got_h141[-1][-1] - tot_rec) < 0.05)


# ------------------------------------------------------------------ 3. tiny edge-case datasets
def fixture():
    """Tiny hand-made dataset. CHECK constraints are off so only the columns that matter need values."""
    con = sqlite3.connect(":memory:")
    con.executescript(open(os.path.join(ROOT, "schema", "schema.sql"), encoding="utf-8").read())
    con.execute("PRAGMA foreign_keys = OFF")
    con.execute("PRAGMA ignore_check_constraints = ON")
    info = {}

    def ins(table, rows):
        if table not in info:
            info[table] = [(r[1], r[2], r[3]) for r in con.execute(f"PRAGMA table_info({table})")]
        for row in rows:
            vals = [row[n] if n in row else ((0 if t in ("INTEGER", "REAL") else f"{table[:3]}-{n}-{id(row)}") if nn else None)
                    for n, t, nn in info[table]]
            con.execute(f"INSERT INTO {table} VALUES ({','.join('?' * len(vals))})", vals)

    ins("airports", [dict(airport_id=1, iata_code="AAA", is_cargo_hub=1), dict(airport_id=2, iata_code="BBB", is_cargo_hub=1),
                     dict(airport_id=3, iata_code="CCC", is_cargo_hub=0)])
    ins("airlines", [dict(airline_id=1, name="Air One"), dict(airline_id=2, name="Air Two"), dict(airline_id=3, name="Air Zero")])
    ins("aircraft_types", [dict(type_id=1, model="M1", max_volume_m3=100.0), dict(type_id=2, model="M2", max_volume_m3=100.0)])
    ins("aircraft", [dict(aircraft_id=1, tail_number="T2", type_id=1, airline_id=1, status="active"),
                     dict(aircraft_id=2, tail_number="T1", type_id=1, airline_id=1, status="active"),
                     dict(aircraft_id=3, tail_number="T3", type_id=2, airline_id=2, status="active")])
    fl = lambda i, ac, o, d, st="completed": dict(flight_id=i, flight_number=f"F{i}", aircraft_id=ac, origin_airport_id=o, destination_airport_id=d,
                                                  scheduled_departure=f"2025-03-{i:02d} 10:00:00", scheduled_arrival=f"2025-03-{i:02d} 14:00:00",
                                                  actual_departure=f"2025-03-{i:02d} 10:00:00", actual_arrival=f"2025-03-{i:02d} 14:00:00", status=st)
    # T2 and T1 both fly 2 completed flights (tie -> smaller tail T1); T1 visits both hubs, T2 only AAA; T3 visits both hubs
    ins("flights", [fl(1, 1, 3, 1), fl(2, 1, 3, 1), fl(3, 2, 3, 1), fl(4, 2, 3, 2), fl(5, 3, 3, 1), fl(6, 3, 1, 2), fl(7, 1, 1, 2, "cancelled")])
    ins("customers", [dict(customer_id=1, name="C1"), dict(customer_id=2, name="C2"), dict(customer_id=3, name="C3")])
    sh = lambda i, c, d, vol, st="delivered": dict(shipment_id=i, customer_id=c, origin_airport_id=3, destination_airport_id=d,
                                                   total_volume_m3=vol, total_weight_kg=10.0, status=st)
    # flight 5 carries 30 + 30 m3 (60 % of 100 -> half full only when summed); flight 6 carries 70 m3 once
    ins("shipments", [sh(1, 1, 1, 30.0), sh(2, 1, 2, 30.0), sh(3, 2, 1, 70.0), sh(4, 2, 2, 1.0, "cancelled")])
    ins("flight_cargo", [dict(flight_cargo_id=1, shipment_id=1, flight_id=5, leg_number=1, load_sequence=1, leg_status="flown"),
                         dict(flight_cargo_id=2, shipment_id=2, flight_id=5, leg_number=1, load_sequence=2, leg_status="flown"),
                         dict(flight_cargo_id=3, shipment_id=3, flight_id=6, leg_number=1, load_sequence=1, leg_status="flown")])
    ins("maintenance_records", [dict(maintenance_id=1, aircraft_id=1, check_type="line", status="completed", work_order_number="W1",
                                     parts_cost_usd=1.0, labor_cost_usd=1.0)])
    ins("invoices", [dict(invoice_id=1, shipment_id=1, issued_date="2025-10-01", amount_usd=100.0, status="unpaid"),
                     dict(invoice_id=2, shipment_id=3, issued_date="2025-10-01", amount_usd=100.0, status="partially_paid")])
    ins("payments", [dict(payment_id=1, invoice_id=2, customer_id=2, payment_date="2025-12-01", amount_usd=10.0, method="ach")])
    return con


def layer3():
    print("\n== 3. Edge-case fixtures ==")
    con = fixture()
    check("M01 LEFT JOIN keeps an airline with zero aircraft", run(con, "M01") == [("Air One", 2), ("Air Two", 1), ("Air Zero", 0)], str(run(con, "M01")))
    check("M15 anti-join: aircraft without maintenance records", run(con, "M15") == [("T1",), ("T3",)], str(run(con, "M15")))
    check("H01 tie on completed flights broken by smaller tail number; cancelled flight ignored",
          run(con, "H01") == [("Air One", "T1", 2), ("Air Two", "T3", 2)], str(run(con, "H01")))
    check("H08 volume summed per flight before comparing with 50% capacity", run(con, "H08") == [("M2", 2)], str(run(con, "H08")))
    check("H09 relational division: aircraft that reached every hub", run(con, "H09") == [("T1",), ("T3",)], str(run(con, "H09")))
    check("H22 customers with a recent payment are excluded; open invoices counted", run(con, "H22") == [("C1", 1)], str(run(con, "H22")))
    check("H33 cancelled shipments do not count towards covering every hub", run(con, "H33") == [(1, "C1")], str(run(con, "H33")))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--db", default=os.path.join(ROOT, "databases", "cargo_normal.db")); a = ap.parse_args()
    con = sqlite3.connect(a.db)
    layer1(con); layer2(con); layer3()
    print(f"\nRESULT: {'ALL GOLD CHECKS PASSED' if not fails else str(len(fails)) + ' FAILED: ' + ', '.join(fails)}")
    sys.exit(1 if fails else 0)
