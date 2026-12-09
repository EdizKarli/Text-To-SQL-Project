"""Question bank: 240 base questions (80 easy, 80 moderate, 80 hard), each with ONE Gold SQL query (normal schema)
and FOUR phrasings of the same information need:

  casual              everyday language, no schema terms
  schema_aware        names tables/columns explicitly; [[table]] and [[table.column]] are placeholders that
                      build_questions.py / build_variants.py render with the names of each schema variant
  business_executive  KPI / management vocabulary
  vague               short and underspecified; the answer_spec records the intended reading

Edit questions here, then run questions/build_questions.py and scripts/build_variants.py.
"""
AS_OF = "2025-12-20"
STYLES = ("casual", "schema_aware", "business_executive", "vague")
EASY = [
("E01", ["COUNT", "WHERE"], "One value: number of airports with is_cargo_hub = 1.",
 "SELECT COUNT(*) AS hub_airports FROM airports WHERE is_cargo_hub = 1"),
("E02", ["filtering", "ORDER BY"], "Column: iata_code of airports with night_curfew = 1, ordered by iata_code.",
 "SELECT iata_code FROM airports WHERE night_curfew = 1 ORDER BY iata_code"),
("E03", ["filtering"], "Column: name of airlines whose alliance is 'CargoLink', ordered by name.",
 "SELECT name FROM airlines WHERE alliance = 'CargoLink' ORDER BY name"),
("E04", ["filtering"], "Column: model of aircraft types made by 'Airbus', ordered by model.",
 "SELECT model FROM aircraft_types WHERE manufacturer = 'Airbus' ORDER BY model"),
("E05", ["COUNT", "WHERE"], "One value: number of aircraft with ownership = 'leased'.",
 "SELECT COUNT(*) AS leased_aircraft FROM aircraft WHERE ownership = 'leased'"),
("E06", ["filtering", "<>"], "Columns: tail_number, status of aircraft whose status is not 'active', ordered by tail_number.",
 "SELECT tail_number, status FROM aircraft WHERE status <> 'active' ORDER BY tail_number"),
("E07", ["GROUP BY", "COUNT"], "Columns: loyalty_tier, number of customers; one row per tier, ordered by tier.",
 "SELECT loyalty_tier, COUNT(*) AS customers FROM customers GROUP BY loyalty_tier ORDER BY loyalty_tier"),
("E08", ["filtering", "ORDER BY"], "Columns: name, city of customers with country 'Germany', ordered by name then city.",
 "SELECT name, city FROM customers WHERE country = 'Germany' ORDER BY name, city"),
("E09", ["GROUP BY", "COUNT"], "Columns: warehouse_type, number of warehouses; ordered by type.",
 "SELECT warehouse_type, COUNT(*) AS warehouses FROM warehouses GROUP BY warehouse_type ORDER BY warehouse_type"),
("E10", ["SUM", "WHERE"], "One value: SUM(floor_area_m2) of warehouses of type 'cold_chain'.",
 "SELECT SUM(floor_area_m2) AS cold_chain_area_m2 FROM warehouses WHERE warehouse_type = 'cold_chain'"),
("E11", ["COUNT", "AND"], "One value: crew members with crew_rank 'captain' and is_active = 1.",
 "SELECT COUNT(*) AS active_captains FROM crew_members WHERE crew_rank = 'captain' AND is_active = 1"),
("E12", ["AVG", "ROUND"], "One value: AVG(total_flight_hours) of crew members with rank 'first_officer' (active or not), rounded to 1 decimal.",
 "SELECT ROUND(AVG(total_flight_hours), 1) AS avg_flight_hours FROM crew_members WHERE crew_rank = 'first_officer'"),
("E13", ["COUNT", "WHERE"], "One value: number of flights with flight_type 'charter' (any status).",
 "SELECT COUNT(*) AS charter_flights FROM flights WHERE flight_type = 'charter'"),
("E14", ["MAX"], "One value: the largest distance_km of any flight.",
 "SELECT MAX(distance_km) AS longest_distance_km FROM flights"),
("E15", ["COUNT", "AND"], "One value: cancelled flights with cancellation_reason 'technical'.",
 "SELECT COUNT(*) AS technical_cancellations FROM flights WHERE status = 'cancelled' AND cancellation_reason = 'technical'"),
("E16", ["COUNT", "WHERE"], "One value: flights (any status) with weather_at_departure 'thunderstorm'.",
 "SELECT COUNT(*) AS thunderstorm_flights FROM flights WHERE weather_at_departure = 'thunderstorm'"),
("E17", ["COUNT", "WHERE"], "One value: crew assignments with hotel_required = 1.",
 "SELECT COUNT(*) AS hotel_assignments FROM crew_assignments WHERE hotel_required = 1"),
("E18", ["COUNT", "WHERE"], "One value: maintenance records with is_aog = 1.",
 "SELECT COUNT(*) AS aog_events FROM maintenance_records WHERE is_aog = 1"),
("E19", ["SUM", "AND"], "One value: SUM(parts_cost_usd) of completed 'unscheduled' maintenance, rounded to 2 decimals.",
 "SELECT ROUND(SUM(parts_cost_usd), 2) AS unscheduled_parts_cost_usd FROM maintenance_records WHERE check_type = 'unscheduled' AND status = 'completed'"),
("E20", ["COUNT", "WHERE"], "One value: fuel uplifts with delivery_method 'truck'.",
 "SELECT COUNT(*) AS truck_uplifts FROM fuel_uplifts WHERE delivery_method = 'truck'"),
("E21", ["AVG", "ROUND"], "One value: AVG(density_kg_per_l) over all fuel uplifts, rounded to 3 decimals.",
 "SELECT ROUND(AVG(density_kg_per_l), 3) AS avg_density_kg_per_l FROM fuel_uplifts"),
("E22", ["SUM", "WHERE"], "One value: SUM(quantity_litres) of fuel uplifts with fuel_type 'Jet A'.",
 "SELECT SUM(quantity_litres) AS jet_a_litres FROM fuel_uplifts WHERE fuel_type = 'Jet A'"),
("E23", ["COUNT", "WHERE"], "One value: shipments (any status) with service_level 'express'.",
 "SELECT COUNT(*) AS express_shipments FROM shipments WHERE service_level = 'express'"),
("E24", ["MAX"], "One value: the largest total_weight_kg of any shipment.",
 "SELECT MAX(total_weight_kg) AS heaviest_shipment_kg FROM shipments"),
("E25", ["COUNT", "WHERE"], "One value: shipments with is_temperature_controlled = 1 (any status).",
 "SELECT COUNT(*) AS temperature_controlled_shipments FROM shipments WHERE is_temperature_controlled = 1"),
("E26", ["AVG", "ROUND"], "One value: AVG(declared_value_usd) of 'electronics' shipments (any status), rounded to 2 decimals.",
 "SELECT ROUND(AVG(declared_value_usd), 2) AS avg_electronics_value_usd FROM shipments WHERE commodity_category = 'electronics'"),
("E27", ["COUNT", "WHERE"], "One value: flight_cargo rows (shipment legs) with deck 'lower'.",
 "SELECT COUNT(*) AS lower_deck_legs FROM flight_cargo WHERE deck = 'lower'"),
("E28", ["COUNT", "WHERE"], "One value: flight_cargo rows with uld_type 'BULK'.",
 "SELECT COUNT(*) AS bulk_legs FROM flight_cargo WHERE uld_type = 'BULK'"),
("E29", ["COUNT", "WHERE"], "One value: invoices with sent_via 'edi'.",
 "SELECT COUNT(*) AS edi_invoices FROM invoices WHERE sent_via = 'edi'"),
("E30", ["SUM", "ROUND"], "One value: SUM(discount_usd) over all invoices, rounded to 2 decimals.",
 "SELECT ROUND(SUM(discount_usd), 2) AS total_discount_usd FROM invoices"),
("E31", ["COUNT", "WHERE"], "One value: payments with method 'credit_card'.",
 "SELECT COUNT(*) AS card_payments FROM payments WHERE method = 'credit_card'"),
("E32", ["COUNT", "SUM"], "Two values: number of payments with original_currency 'EUR' and SUM(original_amount) of them, rounded to 2 decimals.",
 "SELECT COUNT(*) AS eur_payments, ROUND(SUM(original_amount), 2) AS total_eur FROM payments WHERE original_currency = 'EUR'"),
("E33", ["GROUP BY", "COUNT"], "Columns: severity, number of incidents; ordered by severity.",
 "SELECT severity, COUNT(*) AS incidents FROM incidents GROUP BY severity ORDER BY severity"),
("E34", ["COUNT", "WHERE"], "One value: incidents with resolved = 0.",
 "SELECT COUNT(*) AS open_incidents FROM incidents WHERE resolved = 0"),
("E35", ["filtering", "ORDER BY"], "Column: claim_number of insurance claims with status 'rejected', ordered.",
 "SELECT claim_number FROM insurance_claims WHERE status = 'rejected' ORDER BY claim_number"),
("E36", ["AVG", "ROUND"], "One value: AVG(claimed_amount_usd) over all insurance claims, rounded to 2 decimals.",
 "SELECT ROUND(AVG(claimed_amount_usd), 2) AS avg_claimed_usd FROM insurance_claims"),
("E37", ["COUNT", "AND"], "One value: customs declarations with declaration_type 'import' and status 'held'.",
 "SELECT COUNT(*) AS held_imports FROM customs_declarations WHERE declaration_type = 'import' AND status = 'held'"),
("E38", ["COUNT", "WHERE"], "One value: customs declarations (export or import) with inspection_required = 1.",
 "SELECT COUNT(*) AS inspections FROM customs_declarations WHERE inspection_required = 1"),
("E39", ["COUNT", "WHERE"], "One value: tracking events with event_code 'DLV'.",
 "SELECT COUNT(*) AS dlv_scans FROM tracking_events WHERE event_code = 'DLV'"),
("E40", ["MAX"], "One value: the highest temperature_c reading in tracking events.",
 "SELECT MAX(temperature_c) AS max_reading_c FROM tracking_events"),
]

MODERATE = [
("M01", ["LEFT JOIN", "GROUP BY"], "Columns: airline name, number of aircraft (any status); all airlines; ordered by count DESC, name.",
 """SELECT al.name AS airline_name, COUNT(a.aircraft_id) AS aircraft
FROM airlines al LEFT JOIN aircraft a ON a.airline_id = al.airline_id
GROUP BY al.airline_id, al.name ORDER BY aircraft DESC, airline_name"""),
("M02", ["JOIN", "GROUP BY"], "Columns: model, number of aircraft with status 'active'; models without active aircraft are omitted; ordered by model.",
 """SELECT t.model, COUNT(*) AS active_aircraft
FROM aircraft a JOIN aircraft_types t ON t.type_id = a.type_id
WHERE a.status = 'active' GROUP BY t.type_id, t.model ORDER BY t.model"""),
("M03", ["JOIN", "COUNT"], "One value: completed flights whose origin airport is IST.",
 """SELECT COUNT(*) AS completed_ist_departures
FROM flights f JOIN airports a ON a.airport_id = f.origin_airport_id
WHERE a.iata_code = 'IST' AND f.status = 'completed'"""),
("M04", ["JOIN x2", "GROUP BY", "LIMIT"], "Columns: origin IATA, destination IATA, completed flights; the 5 directed routes with most completed flights (ties by origin, destination).",
 """SELECT o.iata_code AS origin, d.iata_code AS destination, COUNT(*) AS completed_flights
FROM flights f JOIN airports o ON o.airport_id = f.origin_airport_id JOIN airports d ON d.airport_id = f.destination_airport_id
WHERE f.status = 'completed'
GROUP BY o.iata_code, d.iata_code ORDER BY completed_flights DESC, origin, destination LIMIT 5"""),
("M05", ["multi-hop join", "date arithmetic", "AVG"], "Columns: airline name, average arrival delay in minutes (actual - scheduled arrival, completed flights, early = negative), rounded to 1 decimal; ordered by delay DESC, airline name.",
 """SELECT al.name AS airline_name,
       ROUND(AVG((julianday(f.actual_arrival) - julianday(f.scheduled_arrival)) * 1440), 1) AS avg_arrival_delay_min
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
WHERE f.status = 'completed' GROUP BY al.airline_id, al.name ORDER BY avg_arrival_delay_min DESC, airline_name"""),
("M06", ["multi-hop join", "GROUP BY"], "Columns: airline name, number of cancelled flights; ordered by count DESC, name.",
 """SELECT al.name AS airline_name, COUNT(*) AS cancelled_flights
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
WHERE f.status = 'cancelled' GROUP BY al.airline_id, al.name ORDER BY cancelled_flights DESC, airline_name"""),
("M07", ["multi-hop join", "SUM", "unit conversion"], "Columns: airline name, CO2 in tonnes (SUM(co2_emissions_kg)/1000 over its fuel uplifts), rounded to 1 decimal; ordered DESC.",
 """SELECT al.name AS airline_name, ROUND(SUM(u.co2_emissions_kg) / 1000.0, 1) AS co2_tonnes
FROM fuel_uplifts u JOIN flights f ON f.flight_id = u.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN airlines al ON al.airline_id = a.airline_id
GROUP BY al.airline_id, al.name ORDER BY co2_tonnes DESC, airline_name"""),
("M08", ["JOIN", "AVG"], "Columns: airport region, AVG(price_usd_per_litre) of fuel uplifts at airports in that region, rounded to 4 decimals; ordered DESC.",
 """SELECT ap.region, ROUND(AVG(u.price_usd_per_litre), 4) AS avg_price_usd_per_litre
FROM fuel_uplifts u JOIN airports ap ON ap.airport_id = u.airport_id
GROUP BY ap.region ORDER BY avg_price_usd_per_litre DESC, ap.region"""),
("M09", ["JOIN", "GROUP BY", "HAVING"], "Columns: iata_code, number of warehouses; only airports with at least 4 warehouses; ordered by iata_code.",
 """SELECT a.iata_code, COUNT(*) AS warehouses
FROM warehouses w JOIN airports a ON a.airport_id = w.airport_id
GROUP BY a.airport_id, a.iata_code HAVING COUNT(*) >= 4 ORDER BY a.iata_code"""),
("M10", ["JOIN", "GROUP BY", "HAVING"], "Columns: iata_code, number of bonded warehouses; only airports with more than one; ordered by iata_code.",
 """SELECT a.iata_code, COUNT(*) AS bonded_warehouses
FROM warehouses w JOIN airports a ON a.airport_id = w.airport_id
WHERE w.is_bonded = 1 GROUP BY a.airport_id, a.iata_code HAVING COUNT(*) > 1 ORDER BY a.iata_code"""),
("M11", ["JOIN", "GROUP BY"], "Columns: base airport iata_code, number of active crew members based there; ordered by count DESC, iata_code.",
 """SELECT a.iata_code, COUNT(*) AS active_crew
FROM crew_members m JOIN airports a ON a.airport_id = m.base_airport_id
WHERE m.is_active = 1 GROUP BY a.airport_id, a.iata_code ORDER BY active_crew DESC, a.iata_code"""),
("M12", ["GROUP BY", "AVG"], "Columns: duty_role, AVG(per_diem_usd) rounded to 2 decimals; ordered by duty_role.",
 """SELECT duty_role, ROUND(AVG(per_diem_usd), 2) AS avg_per_diem_usd
FROM crew_assignments GROUP BY duty_role ORDER BY duty_role"""),
("M13", ["multi-hop join", "date arithmetic", "SUM"], "Columns: airline name, total actual block hours (actual arrival - actual departure) of completed flights, rounded to 1 decimal; ordered DESC.",
 """SELECT al.name AS airline_name,
       ROUND(SUM((julianday(f.actual_arrival) - julianday(f.actual_departure)) * 24), 1) AS block_hours
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
WHERE f.status = 'completed' GROUP BY al.airline_id, al.name ORDER BY block_hours DESC, airline_name"""),
("M14", ["GROUP BY", "SUM", "expression"], "Columns: check_type, number of completed records, total cost (parts + labour) rounded to 2 decimals; ordered by cost DESC.",
 """SELECT check_type, COUNT(*) AS completed_records, ROUND(SUM(parts_cost_usd + labor_cost_usd), 2) AS total_cost_usd
FROM maintenance_records WHERE status = 'completed' GROUP BY check_type ORDER BY total_cost_usd DESC, check_type"""),
("M15", ["NOT EXISTS", "anti-join"], "Column: tail_number of aircraft without any maintenance record; ordered.",
 """SELECT a.tail_number FROM aircraft a
WHERE NOT EXISTS (SELECT 1 FROM maintenance_records m WHERE m.aircraft_id = a.aircraft_id) ORDER BY a.tail_number"""),
("M16", ["JOIN", "GROUP BY", "HAVING"], "Columns: customer name, country, number of non-cancelled shipments; only customers with more than 100; ordered by count DESC, customer_id.",
 """SELECT c.name, c.country, COUNT(*) AS shipments
FROM customers c JOIN shipments s ON s.customer_id = c.customer_id
WHERE s.status <> 'cancelled' GROUP BY c.customer_id, c.name, c.country HAVING COUNT(*) > 100
ORDER BY shipments DESC, c.customer_id"""),
("M17", ["GROUP BY", "AVG"], "Columns: commodity_category, AVG(chargeable_weight_kg) of delivered shipments, rounded to 1 decimal; ordered by category.",
 """SELECT commodity_category, ROUND(AVG(chargeable_weight_kg), 1) AS avg_chargeable_kg
FROM shipments WHERE status = 'delivered' GROUP BY commodity_category ORDER BY commodity_category"""),
("M18", ["multi-hop join", "SUM"], "Columns: customer sales_region, SUM(invoice amount_usd) rounded to 2 decimals; ordered DESC.",
 """SELECT c.sales_region, ROUND(SUM(i.amount_usd), 2) AS invoiced_usd
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
GROUP BY c.sales_region ORDER BY invoiced_usd DESC, c.sales_region"""),
("M19", ["JOIN", "GROUP BY"], "Columns: origin iata_code, number of dangerous-goods shipments (any status) from there; ordered by count DESC, iata_code.",
 """SELECT a.iata_code, COUNT(*) AS dg_shipments
FROM shipments s JOIN airports a ON a.airport_id = s.origin_airport_id
WHERE s.is_dangerous_goods = 1 GROUP BY a.airport_id, a.iata_code ORDER BY dg_shipments DESC, a.iata_code"""),
("M20", ["GROUP BY", "COUNT", "SUM"], "Columns: method, number of payments, SUM(amount_usd) rounded to 2 decimals; ordered by method.",
 """SELECT method, COUNT(*) AS payments, ROUND(SUM(amount_usd), 2) AS total_usd
FROM payments GROUP BY method ORDER BY method"""),
("M21", ["GROUP BY", "WHERE"], "Columns: sent_via, number of invoices with status 'paid'; ordered by sent_via.",
 "SELECT sent_via, COUNT(*) AS paid_invoices FROM invoices WHERE status = 'paid' GROUP BY sent_via ORDER BY sent_via"),
("M22", ["JOIN", "date arithmetic", "AVG"], "Columns: payment method, average days between invoice issued_date and payment_date over all payments, rounded to 1 decimal; ordered by method.",
 """SELECT p.method, ROUND(AVG(julianday(p.payment_date) - julianday(i.issued_date)), 1) AS avg_days_to_pay
FROM payments p JOIN invoices i ON i.invoice_id = p.invoice_id GROUP BY p.method ORDER BY p.method"""),
("M23", ["JOIN", "GROUP BY", "conditional aggregation"], "Columns: customer name, number of unpaid invoices (status 'unpaid'); only customers with at least 20; ordered by count DESC, customer_id.",
 """SELECT c.name, COUNT(*) AS unpaid_invoices
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
WHERE i.status = 'unpaid' GROUP BY c.customer_id, c.name HAVING COUNT(*) >= 20 ORDER BY unpaid_invoices DESC, c.customer_id"""),
("M24", ["JOIN", "GROUP BY", "LIMIT"], "Columns: iata_code, number of incidents reported at that airport; top 5 by count (ties by iata_code).",
 """SELECT a.iata_code, COUNT(*) AS incidents
FROM incidents i JOIN airports a ON a.airport_id = i.airport_id
GROUP BY a.airport_id, a.iata_code ORDER BY incidents DESC, a.iata_code LIMIT 5"""),
("M25", ["multi-hop join", "GROUP BY"], "Columns: commodity_category, number of incidents on its shipments' legs; ordered by count DESC, category.",
 """SELECT s.commodity_category, COUNT(*) AS incidents
FROM incidents i JOIN flight_cargo fc ON fc.flight_cargo_id = i.flight_cargo_id JOIN shipments s ON s.shipment_id = fc.shipment_id
GROUP BY s.commodity_category ORDER BY incidents DESC, s.commodity_category"""),
("M26", ["GROUP BY", "SUM", "WHERE"], "Columns: insurer_name, number of paid claims, SUM(approved_amount_usd) of them rounded to 2 decimals; ordered by insurer.",
 """SELECT insurer_name, COUNT(*) AS paid_claims, ROUND(SUM(approved_amount_usd), 2) AS paid_out_usd
FROM insurance_claims WHERE status = 'paid' GROUP BY insurer_name ORDER BY insurer_name"""),
("M27", ["conditional aggregation", "percentages"], "Columns: coverage_type, number of claims, rejection rate in percent (rejected / all claims * 100) rounded to 1 decimal; ordered by coverage_type.",
 """SELECT coverage_type, COUNT(*) AS claims,
       ROUND(100.0 * SUM(CASE WHEN status = 'rejected' THEN 1 ELSE 0 END) / COUNT(*), 1) AS rejection_rate_pct
FROM insurance_claims GROUP BY coverage_type ORDER BY coverage_type"""),
("M28", ["JOIN", "GROUP BY", "SUM"], "Columns: commodity_category, SUM(duty_amount_usd) over import declarations (any status), rounded to 2 decimals; ordered DESC.",
 """SELECT s.commodity_category, ROUND(SUM(d.duty_amount_usd), 2) AS import_duty_usd
FROM customs_declarations d JOIN shipments s ON s.shipment_id = d.shipment_id
WHERE d.declaration_type = 'import' GROUP BY s.commodity_category ORDER BY import_duty_usd DESC, s.commodity_category"""),
("M29", ["GROUP BY", "AND"], "Columns: broker_name, number of cleared import declarations; ordered by count DESC, broker.",
 """SELECT broker_name, COUNT(*) AS cleared_imports FROM customs_declarations
WHERE declaration_type = 'import' AND status = 'cleared' GROUP BY broker_name ORDER BY cleared_imports DESC, broker_name"""),
("M30", ["date arithmetic", "AVG", "HAVING"], "Columns: customs_country, number of cleared exports, average clearance hours (submitted to cleared) rounded to 2 decimals; countries with at least 100 cleared exports; ordered by hours DESC.",
 """SELECT customs_country, COUNT(*) AS cleared_exports,
       ROUND(AVG((julianday(cleared_at) - julianday(submitted_at)) * 24), 2) AS avg_clearance_hours
FROM customs_declarations WHERE declaration_type = 'export' AND status = 'cleared'
GROUP BY customs_country HAVING COUNT(*) >= 100 ORDER BY avg_clearance_hours DESC, customs_country"""),
("M31", ["JOIN", "GROUP BY"], "Columns: warehouse_type, number of RCS (received-from-shipper) tracking events at warehouses of that type; ordered by type.",
 """SELECT w.warehouse_type, COUNT(*) AS rcs_scans
FROM tracking_events e JOIN warehouses w ON w.warehouse_id = e.warehouse_id
WHERE e.event_code = 'RCS' GROUP BY w.warehouse_type ORDER BY w.warehouse_type"""),
("M32", ["GROUP BY", "AVG"], "Columns: service_level, AVG(pieces) over all shipments rounded to 2 decimals; ordered by service_level.",
 "SELECT service_level, ROUND(AVG(pieces), 2) AS avg_pieces FROM shipments GROUP BY service_level ORDER BY service_level"),
("M33", ["JOIN", "date filtering", "GROUP BY"], "Columns: tail_number, number of flights (any status) scheduled to depart in December 2025; ordered by tail_number.",
 """SELECT a.tail_number, COUNT(*) AS december_flights
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id
WHERE f.scheduled_departure >= '2025-12-01' AND f.scheduled_departure < '2026-01-01'
GROUP BY a.aircraft_id, a.tail_number ORDER BY a.tail_number"""),
("M34", ["CTE", "AVG of counts"], "Columns: model, average number of shipments per flight over flights that carry at least one shipment, rounded to 2 decimals; ordered by model.",
 """WITH n AS (SELECT flight_id, COUNT(*) AS shipments FROM flight_cargo GROUP BY flight_id)
SELECT t.model, ROUND(AVG(n.shipments), 2) AS avg_shipments_per_flight
FROM n JOIN flights f ON f.flight_id = n.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN aircraft_types t ON t.type_id = a.type_id GROUP BY t.type_id, t.model ORDER BY t.model"""),
("M35", ["JOIN", "GROUP BY", "SUM"], "Columns: deck, SUM(total_weight_kg) of shipments on flown legs on that deck, rounded to 1 decimal; ordered by deck.",
 """SELECT fc.deck, ROUND(SUM(s.total_weight_kg), 1) AS kg_flown
FROM flight_cargo fc JOIN shipments s ON s.shipment_id = fc.shipment_id
WHERE fc.leg_status = 'flown' GROUP BY fc.deck ORDER BY fc.deck"""),
("M36", ["GROUP BY", "date arithmetic"], "Columns: delay_code, number of flights, average departure delay in minutes rounded to 1 decimal; flights with a delay code only; ordered by delay_code.",
 """SELECT delay_code, COUNT(*) AS flights,
       ROUND(AVG((julianday(actual_departure) - julianday(scheduled_departure)) * 1440), 1) AS avg_delay_min
FROM flights WHERE delay_code IS NOT NULL GROUP BY delay_code ORDER BY delay_code"""),
("M37", ["GROUP BY", "COUNT", "SUM"], "Columns: sales_region, number of customers, SUM(credit_limit_usd); ordered by sales_region.",
 """SELECT sales_region, COUNT(*) AS customers, SUM(credit_limit_usd) AS total_credit_limit_usd
FROM customers GROUP BY sales_region ORDER BY sales_region"""),
("M38", ["JOIN", "GROUP BY"], "Columns: crew_rank, number of active crew members type-rated on the '747-8F'; ordered by rank.",
 """SELECT m.crew_rank, COUNT(*) AS rated_crew
FROM crew_members m JOIN aircraft_types t ON t.type_id = m.type_rating_id
WHERE t.model = '747-8F' AND m.is_active = 1 GROUP BY m.crew_rank ORDER BY m.crew_rank"""),
("M39", ["NOT EXISTS", "anti-join"], "Column: iata_code of airports with no warehouse of type 'cold_chain'; ordered.",
 """SELECT a.iata_code FROM airports a
WHERE NOT EXISTS (SELECT 1 FROM warehouses w WHERE w.airport_id = a.airport_id AND w.warehouse_type = 'cold_chain')
ORDER BY a.iata_code"""),
("M40", ["GROUP BY", "SUM"], "Columns: supplier_name, SUM(quantity_litres) supplied; ordered by litres DESC.",
 """SELECT supplier_name, SUM(quantity_litres) AS litres
FROM fuel_uplifts GROUP BY supplier_name ORDER BY litres DESC, supplier_name"""),
]

HARD = [
("H01", ["CTE", "ROW_NUMBER", "tie-breaking"], "Columns: airline name, tail_number, completed flights: per airline the aircraft with most completed flights (ties: smaller tail_number); ordered by airline name.",
 """WITH c AS (
  SELECT a.airline_id, a.tail_number, COUNT(*) AS completed_flights
  FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id
  WHERE f.status = 'completed' GROUP BY a.aircraft_id, a.airline_id, a.tail_number
), r AS (
  SELECT c.*, ROW_NUMBER() OVER (PARTITION BY airline_id ORDER BY completed_flights DESC, tail_number) AS rn FROM c
)
SELECT al.name AS airline_name, r.tail_number, r.completed_flights
FROM r JOIN airlines al ON al.airline_id = r.airline_id WHERE r.rn = 1 ORDER BY airline_name"""),
("H02", ["CTE", "ROW_NUMBER", "multi-hop join"], "Columns: destination iata_code, airline name, completed arrivals: per destination airport the airline with most completed arrivals (ties: airline name); ordered by iata_code.",
 """WITH c AS (
  SELECT f.destination_airport_id AS ap, a.airline_id, COUNT(*) AS arrivals
  FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id
  WHERE f.status = 'completed' GROUP BY f.destination_airport_id, a.airline_id
), r AS (
  SELECT c.ap, al.name, c.arrivals,
         ROW_NUMBER() OVER (PARTITION BY c.ap ORDER BY c.arrivals DESC, al.name) AS rn
  FROM c JOIN airlines al ON al.airline_id = c.airline_id
)
SELECT ap.iata_code, r.name AS airline_name, r.arrivals AS completed_arrivals
FROM r JOIN airports ap ON ap.airport_id = r.ap WHERE r.rn = 1 ORDER BY ap.iata_code"""),
("H03", ["window SUM", "running total", "date functions"], "Columns: month 'YYYY-MM' of issued_date, invoiced amount that month, running total since January; both rounded to 2 decimals; 2025 only; ordered by month.",
 """WITH m AS (
  SELECT substr(issued_date, 1, 7) AS month, SUM(amount_usd) AS invoiced
  FROM invoices WHERE issued_date >= '2025-01-01' AND issued_date < '2026-01-01' GROUP BY substr(issued_date, 1, 7)
)
SELECT month, ROUND(invoiced, 2) AS invoiced_usd, ROUND(SUM(invoiced) OVER (ORDER BY month), 2) AS cumulative_usd
FROM m ORDER BY month"""),
("H04", ["LAG", "month over month"], "Columns: month 'YYYY-MM' of actual_departure, completed flights, change versus the previous month (NULL for the first month); ordered by month.",
 """WITH m AS (
  SELECT substr(actual_departure, 1, 7) AS month, COUNT(*) AS completed_flights
  FROM flights WHERE status = 'completed' GROUP BY substr(actual_departure, 1, 7)
)
SELECT month, completed_flights, completed_flights - LAG(completed_flights) OVER (ORDER BY month) AS change_vs_previous
FROM m ORDER BY month"""),
("H05", ["LAG", "CTE", "date arithmetic", "LIMIT"], "Columns: tail_number, average ground time in hours between an aircraft's completed flight's actual arrival and its next completed flight's actual departure, rounded to 1 decimal; the 5 aircraft with the shortest average; ties by tail_number.",
 """WITH s AS (
  SELECT aircraft_id, actual_departure,
         LAG(actual_arrival) OVER (PARTITION BY aircraft_id ORDER BY actual_departure) AS prev_arrival
  FROM flights WHERE status = 'completed'
)
SELECT a.tail_number, ROUND(AVG((julianday(s.actual_departure) - julianday(s.prev_arrival)) * 24), 1) AS avg_ground_hours
FROM s JOIN aircraft a ON a.aircraft_id = s.aircraft_id
WHERE s.prev_arrival IS NOT NULL
GROUP BY a.aircraft_id, a.tail_number ORDER BY avg_ground_hours ASC, a.tail_number LIMIT 5"""),
("H06", ["CTE", "share of total", "scalar subquery"], "Columns: customer name, invoiced USD (rounded 2), share of all invoiced revenue in percent (rounded 2); customers with share above 4%; ordered by share DESC.",
 """WITH r AS (
  SELECT s.customer_id, SUM(i.amount_usd) AS revenue
  FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id GROUP BY s.customer_id
)
SELECT c.name, ROUND(r.revenue, 2) AS invoiced_usd,
       ROUND(100.0 * r.revenue / (SELECT SUM(amount_usd) FROM invoices), 2) AS share_pct
FROM r JOIN customers c ON c.customer_id = r.customer_id
WHERE 100.0 * r.revenue / (SELECT SUM(amount_usd) FROM invoices) > 4
ORDER BY share_pct DESC"""),
("H07", ["CTE", "DENSE_RANK", "multi-hop join"], "Columns: rank (DENSE_RANK by tonnes), origin iata_code, tonnes of cargo departing on flown legs (SUM(total_weight_kg)/1000, rounded 1); airports ranked 1-5; ordered by rank, iata_code.",
 """WITH t AS (
  SELECT f.origin_airport_id AS ap, SUM(s.total_weight_kg) / 1000.0 AS tonnes
  FROM flight_cargo fc JOIN flights f ON f.flight_id = fc.flight_id JOIN shipments s ON s.shipment_id = fc.shipment_id
  WHERE fc.leg_status = 'flown' GROUP BY f.origin_airport_id
), r AS (SELECT ap, tonnes, DENSE_RANK() OVER (ORDER BY tonnes DESC) AS rnk FROM t)
SELECT r.rnk AS tonnage_rank, a.iata_code, ROUND(r.tonnes, 1) AS tonnes
FROM r JOIN airports a ON a.airport_id = r.ap WHERE r.rnk <= 5 ORDER BY r.rnk, a.iata_code"""),
("H08", ["CTE", "join multiplication", "capacity ratio"], "Columns: model, number of completed flights whose loaded volume (sum of shipment total_volume_m3) exceeded 50% of the type's max_volume_m3; models with none omitted; ordered by model.",
 """WITH v AS (
  SELECT fc.flight_id, SUM(s.total_volume_m3) AS m3
  FROM flight_cargo fc JOIN shipments s ON s.shipment_id = fc.shipment_id GROUP BY fc.flight_id
)
SELECT t.model, COUNT(*) AS half_full_flights
FROM v JOIN flights f ON f.flight_id = v.flight_id AND f.status = 'completed'
JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN aircraft_types t ON t.type_id = a.type_id
WHERE v.m3 > 0.5 * t.max_volume_m3 GROUP BY t.type_id, t.model ORDER BY t.model"""),
("H09", ["relational division", "COUNT DISTINCT", "scalar subquery"], "Column: tail_number of aircraft whose completed flights landed at every airport flagged as a cargo hub; ordered by tail_number.",
 """SELECT a.tail_number
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN airports p ON p.airport_id = f.destination_airport_id
WHERE f.status = 'completed' AND p.is_cargo_hub = 1
GROUP BY a.aircraft_id, a.tail_number
HAVING COUNT(DISTINCT p.airport_id) = (SELECT COUNT(*) FROM airports WHERE is_cargo_hub = 1) ORDER BY a.tail_number"""),
("H10", ["expression filter", "GROUP BY"], "Columns: customs_country, number of import declarations whose duty + VAT exceeds 20% of the customs value; countries with none omitted; ordered by count DESC, country.",
 """SELECT customs_country, COUNT(*) AS high_tax_imports
FROM customs_declarations
WHERE declaration_type = 'import' AND duty_amount_usd + vat_amount_usd > 0.2 * customs_value_usd
GROUP BY customs_country ORDER BY high_tax_imports DESC, customs_country"""),
("H11", ["self-join on events", "date arithmetic", "HAVING", "LIMIT"], "Columns: warehouse_code, delivered shipments, average hours between the RCF and DLV events of the same shipment at that warehouse (rounded 2); warehouses with at least 20 such shipments; the 3 with the longest average.",
 """SELECT w.warehouse_code, COUNT(*) AS deliveries,
       ROUND(AVG((julianday(d.event_time) - julianday(r.event_time)) * 24), 2) AS avg_dwell_hours
FROM tracking_events r
JOIN tracking_events d ON d.shipment_id = r.shipment_id AND d.event_code = 'DLV'
JOIN warehouses w ON w.warehouse_id = r.warehouse_id
WHERE r.event_code = 'RCF'
GROUP BY w.warehouse_id, w.warehouse_code HAVING COUNT(*) >= 20
ORDER BY avg_dwell_hours DESC, w.warehouse_code LIMIT 3"""),
("H12", ["CTE", "MIN per group", "date arithmetic", "LIMIT"], "Columns: origin iata_code, average hours between a shipment's RCS scan and its first DEP event (rounded 2); shipments that departed only; the 5 airports with the longest average.",
 """WITH t AS (
  SELECT shipment_id,
         MIN(CASE WHEN event_code = 'RCS' THEN event_time END) AS rcs,
         MIN(CASE WHEN event_code = 'DEP' THEN event_time END) AS dep
  FROM tracking_events GROUP BY shipment_id
)
SELECT a.iata_code, ROUND(AVG((julianday(t.dep) - julianday(t.rcs)) * 24), 2) AS avg_hours_rcs_to_departure
FROM t JOIN shipments s ON s.shipment_id = t.shipment_id JOIN airports a ON a.airport_id = s.origin_airport_id
WHERE t.rcs IS NOT NULL AND t.dep IS NOT NULL
GROUP BY a.airport_id, a.iata_code ORDER BY avg_hours_rcs_to_departure DESC, a.iata_code LIMIT 5"""),
("H13", ["ROW_NUMBER", "multi-hop join"], "Columns: model, work_order_number, cost (parts + labour, rounded 2): per aircraft model the most expensive completed maintenance record; ordered by model.",
 """WITH m AS (
  SELECT t.model, r.work_order_number, r.parts_cost_usd + r.labor_cost_usd AS cost,
         ROW_NUMBER() OVER (PARTITION BY t.type_id ORDER BY r.parts_cost_usd + r.labor_cost_usd DESC, r.work_order_number) AS rn
  FROM maintenance_records r JOIN aircraft a ON a.aircraft_id = r.aircraft_id JOIN aircraft_types t ON t.type_id = a.type_id
  WHERE r.status = 'completed'
)
SELECT model, work_order_number, ROUND(cost, 2) AS cost_usd FROM m WHERE rn = 1 ORDER BY model"""),
("H14", ["conditional aggregation", "percentages", "multi-hop join"], "Columns: airline name, completed flights, percentage departing more than 15 minutes late (rounded 1); ordered by percentage DESC.",
 """SELECT al.name AS airline_name, COUNT(*) AS completed_flights,
       ROUND(100.0 * SUM(CASE WHEN (julianday(f.actual_departure) - julianday(f.scheduled_departure)) * 1440 > 15 THEN 1 ELSE 0 END) / COUNT(*), 1) AS late_departure_pct
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
WHERE f.status = 'completed' GROUP BY al.airline_id, al.name ORDER BY late_departure_pct DESC, airline_name"""),
("H15", ["multi-hop join", "ratio", "AVG"], "Columns: loyalty_tier, average discount as a percentage of the pre-discount total (discount / (amount + discount) * 100) per invoice, rounded 2; ordered by tier.",
 """SELECT c.loyalty_tier, ROUND(AVG(100.0 * i.discount_usd / (i.amount_usd + i.discount_usd)), 2) AS avg_discount_pct
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
GROUP BY c.loyalty_tier ORDER BY c.loyalty_tier"""),
("H16", ["multi-hop join", "cross-table comparison"], "Columns: tail_number, number of completed flights whose takeoff_weight_kg exceeded 95% of the type's max_takeoff_weight_kg; aircraft with none omitted; ordered by count DESC, tail_number.",
 """SELECT a.tail_number, COUNT(*) AS heavy_takeoffs
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN aircraft_types t ON t.type_id = a.type_id
WHERE f.takeoff_weight_kg > 0.95 * t.max_takeoff_weight_kg
GROUP BY a.aircraft_id, a.tail_number ORDER BY heavy_takeoffs DESC, a.tail_number"""),
("H17", ["conditional aggregation", "date filtering"], "Columns: original_currency, average exchange_rate_to_usd for payments dated January-June 2025 and July-December 2025 (each rounded 6); non-USD currencies only; ordered by currency.",
 """SELECT original_currency,
       ROUND(AVG(CASE WHEN payment_date < '2025-07-01' THEN exchange_rate_to_usd END), 6) AS avg_rate_h1,
       ROUND(AVG(CASE WHEN payment_date >= '2025-07-01' THEN exchange_rate_to_usd END), 6) AS avg_rate_h2
FROM payments WHERE original_currency <> 'USD' AND payment_date >= '2025-01-01'
GROUP BY original_currency ORDER BY original_currency"""),
("H18", ["self-join", "date arithmetic", "GROUP BY"], "Columns: connecting airport iata_code, number of two-leg shipments whose ground time there (leg 2 actual departure - leg 1 actual arrival) exceeded 48 hours; both legs flown; ordered by count DESC, iata_code.",
 """SELECT a.iata_code, COUNT(*) AS long_connections
FROM flight_cargo l1
JOIN flight_cargo l2 ON l2.shipment_id = l1.shipment_id AND l2.leg_number = 2
JOIN flights f1 ON f1.flight_id = l1.flight_id JOIN flights f2 ON f2.flight_id = l2.flight_id
JOIN airports a ON a.airport_id = f1.destination_airport_id
WHERE l1.leg_number = 1 AND f1.status = 'completed' AND f2.status = 'completed'
  AND (julianday(f2.actual_departure) - julianday(f1.actual_arrival)) * 24 > 48
GROUP BY a.airport_id, a.iata_code ORDER BY long_connections DESC, a.iata_code"""),
("H19", ["date arithmetic", "AVG", "WHERE"], "Columns: insurer_name, number of paid claims, average days from filed_date to settlement_date (rounded 1); ordered by average ASC.",
 """SELECT insurer_name, COUNT(*) AS paid_claims,
       ROUND(AVG(julianday(settlement_date) - julianday(filed_date)), 1) AS avg_days_to_settle
FROM insurance_claims WHERE status = 'paid' GROUP BY insurer_name ORDER BY avg_days_to_settle ASC, insurer_name"""),
("H20", ["self-join", "GROUP BY", "LIMIT"], "Columns: captain employee_number, first officer employee_number, completed flights flown together (captain + first_officer roles on the same flight); pairs with at least 10 flights together; ordered by count DESC, captain, first officer.",
 """SELECT mc.employee_number AS captain, mf.employee_number AS first_officer, COUNT(*) AS flights_together
FROM crew_assignments c
JOIN crew_assignments fo ON fo.flight_id = c.flight_id AND fo.duty_role = 'first_officer'
JOIN crew_members mc ON mc.crew_member_id = c.crew_member_id JOIN crew_members mf ON mf.crew_member_id = fo.crew_member_id
WHERE c.duty_role = 'captain' AND c.assignment_status = 'completed'
GROUP BY mc.employee_number, mf.employee_number HAVING COUNT(*) >= 10 ORDER BY flights_together DESC, captain, first_officer"""),
("H21", ["conditional aggregation", "HAVING", "quarters"], "Columns: origin iata_code, completed departures in Q3 2025 (Jul-Sep, by actual_departure), in Q4 2025 (Oct-Dec); airports where Q4 > Q3; ordered by iata_code.",
 """SELECT a.iata_code,
       SUM(CASE WHEN f.actual_departure >= '2025-07-01' AND f.actual_departure < '2025-10-01' THEN 1 ELSE 0 END) AS q3_departures,
       SUM(CASE WHEN f.actual_departure >= '2025-10-01' AND f.actual_departure < '2026-01-01' THEN 1 ELSE 0 END) AS q4_departures
FROM flights f JOIN airports a ON a.airport_id = f.origin_airport_id
WHERE f.status = 'completed'
GROUP BY a.airport_id, a.iata_code
HAVING q4_departures > q3_departures ORDER BY a.iata_code"""),
("H22", ["NOT EXISTS", "date window", "multi-hop join"], f"Columns: customer name, number of invoices not fully paid (status unpaid or partially_paid); only customers with no payment at all in the 60 days before {AS_OF} (payment_date >= 2025-10-21); ordered by count DESC, customer_id.",
 f"""SELECT c.name, COUNT(*) AS open_invoices
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
WHERE i.status IN ('unpaid', 'partially_paid')
  AND NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.customer_id AND p.payment_date >= date('{AS_OF}', '-60 days'))
GROUP BY c.customer_id, c.name ORDER BY open_invoices DESC, c.customer_id"""),
("H23", ["EXISTS x2", "multi-hop join"], "Columns: model, number of flights (any status) carrying at least one dangerous-goods shipment AND at least one temperature-controlled shipment; ordered by model.",
 """SELECT t.model, COUNT(*) AS mixed_flights
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN aircraft_types t ON t.type_id = a.type_id
WHERE EXISTS (SELECT 1 FROM flight_cargo fc JOIN shipments s ON s.shipment_id = fc.shipment_id
              WHERE fc.flight_id = f.flight_id AND s.is_dangerous_goods = 1)
  AND EXISTS (SELECT 1 FROM flight_cargo fc JOIN shipments s ON s.shipment_id = fc.shipment_id
              WHERE fc.flight_id = f.flight_id AND s.is_temperature_controlled = 1)
GROUP BY t.type_id, t.model ORDER BY t.model"""),
("H24", ["NTILE", "CTE"], "Columns: commodity_category, number of its shipments in the heaviest quarter of all shipments (NTILE(4) over total_weight_kg, ties by shipment_id); ordered by count DESC, category.",
 """WITH q AS (SELECT commodity_category, NTILE(4) OVER (ORDER BY total_weight_kg, shipment_id) AS quartile FROM shipments)
SELECT commodity_category, COUNT(*) AS heaviest_quartile_shipments
FROM q WHERE quartile = 4 GROUP BY commodity_category ORDER BY heaviest_quartile_shipments DESC, commodity_category"""),
("H25", ["date arithmetic", "MIN/MAX", "HAVING", "LIMIT"], "Columns: customer name, non-cancelled shipments, average days between bookings = (last booking_date - first booking_date) / (shipments - 1), rounded 2; customers with at least 20 such shipments; the 5 with the shortest average, ties by customer_id.",
 """SELECT c.name, COUNT(*) AS shipments,
       ROUND((julianday(MAX(s.booking_date)) - julianday(MIN(s.booking_date))) / (COUNT(*) - 1), 2) AS avg_days_between_bookings
FROM customers c JOIN shipments s ON s.customer_id = c.customer_id
WHERE s.status <> 'cancelled'
GROUP BY c.customer_id, c.name HAVING COUNT(*) >= 20
ORDER BY avg_days_between_bookings ASC, c.customer_id LIMIT 5"""),
("H26", ["SUM", "HAVING", "date filtering"], "Columns: employee_number, block hours credited (SUM(block_minutes_credited)/60, rounded 1) on completed assignments reporting in November 2025; crew above 40 hours; ordered by hours DESC, employee_number.",
 """SELECT m.employee_number, ROUND(SUM(ca.block_minutes_credited) / 60.0, 1) AS november_block_hours
FROM crew_assignments ca JOIN crew_members m ON m.crew_member_id = ca.crew_member_id
WHERE ca.assignment_status = 'completed' AND ca.report_time >= '2025-11-01' AND ca.report_time < '2025-12-01'
GROUP BY m.crew_member_id, m.employee_number HAVING SUM(ca.block_minutes_credited) / 60.0 > 40
ORDER BY november_block_hours DESC, m.employee_number"""),
("H27", ["multi-hop join", "conditional aggregation", "dates"], "Columns: loyalty_tier, shipments handed over (with a DLV event), on-time percentage (DLV date <= requested_delivery_date) rounded 1; ordered by tier.",
 """SELECT c.loyalty_tier, COUNT(*) AS delivered,
       ROUND(100.0 * SUM(CASE WHEN substr(e.event_time, 1, 10) <= s.requested_delivery_date THEN 1 ELSE 0 END) / COUNT(*), 1) AS on_time_pct
FROM shipments s JOIN tracking_events e ON e.shipment_id = s.shipment_id AND e.event_code = 'DLV'
JOIN customers c ON c.customer_id = s.customer_id
GROUP BY c.loyalty_tier ORDER BY c.loyalty_tier"""),
("H28", ["conditional aggregation", "date functions", "percentages"], "Columns: booking month 'YYYY-MM', shipments booked, express share in percent (rounded 1); all bookings incl. cancelled; ordered by month.",
 """SELECT substr(booking_date, 1, 7) AS month, COUNT(*) AS bookings,
       ROUND(100.0 * SUM(CASE WHEN service_level = 'express' THEN 1 ELSE 0 END) / COUNT(*), 1) AS express_share_pct
FROM shipments GROUP BY substr(booking_date, 1, 7) ORDER BY month"""),
("H29", ["CTE", "compare with group average"], "Columns: airline name, tail_number, completed block hours (rounded 1) of aircraft whose completed block hours exceed the average of their airline's flying aircraft; ordered by airline name, hours DESC.",
 """WITH h AS (
  SELECT a.airline_id, a.tail_number, SUM((julianday(f.actual_arrival) - julianday(f.actual_departure)) * 24) AS hours
  FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id
  WHERE f.status = 'completed' GROUP BY a.aircraft_id, a.airline_id, a.tail_number
), avg_h AS (SELECT airline_id, AVG(hours) AS avg_hours FROM h GROUP BY airline_id)
SELECT al.name AS airline_name, h.tail_number, ROUND(h.hours, 1) AS block_hours
FROM h JOIN avg_h ON avg_h.airline_id = h.airline_id JOIN airlines al ON al.airline_id = h.airline_id
WHERE h.hours > avg_h.avg_hours ORDER BY airline_name, block_hours DESC"""),
("H30", ["CTE", "join multiplication", "HAVING", "LIMIT"], "Columns: origin iata, destination iata, flights, average payload load factor in percent (cargo kg on the flight / max_payload_kg * 100, rounded 1) over completed flights carrying cargo; routes with at least 10 such flights; top 5 by load factor.",
 """WITH l AS (
  SELECT fc.flight_id, SUM(s.total_weight_kg) AS kg
  FROM flight_cargo fc JOIN shipments s ON s.shipment_id = fc.shipment_id GROUP BY fc.flight_id
)
SELECT o.iata_code AS origin, d.iata_code AS destination, COUNT(*) AS flights,
       ROUND(AVG(l.kg * 100.0 / t.max_payload_kg), 1) AS avg_load_factor_pct
FROM l JOIN flights f ON f.flight_id = l.flight_id AND f.status = 'completed'
JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN aircraft_types t ON t.type_id = a.type_id
JOIN airports o ON o.airport_id = f.origin_airport_id JOIN airports d ON d.airport_id = f.destination_airport_id
GROUP BY o.iata_code, d.iata_code HAVING COUNT(*) >= 10
ORDER BY avg_load_factor_pct DESC, origin, destination LIMIT 5"""),
("H31", ["LEFT JOIN", "multi-hop join", "HAVING", "COALESCE"], "Columns: customer name, incidents on their shipments, approved claim amount on those incidents (approved or paid claims; 0 if none, rounded 2); customers with at least 4 incidents; ordered by incidents DESC, customer_id.",
 """SELECT c.name, COUNT(*) AS incidents,
       ROUND(COALESCE(SUM(CASE WHEN ic.status IN ('approved', 'paid') THEN ic.approved_amount_usd END), 0), 2) AS approved_usd
FROM incidents i
JOIN flight_cargo fc ON fc.flight_cargo_id = i.flight_cargo_id JOIN shipments s ON s.shipment_id = fc.shipment_id
JOIN customers c ON c.customer_id = s.customer_id
LEFT JOIN insurance_claims ic ON ic.incident_id = i.incident_id
GROUP BY c.customer_id, c.name HAVING COUNT(*) >= 4 ORDER BY incidents DESC, c.customer_id"""),
("H32", ["LAG", "CTE", "delay propagation"], "Columns: airline name, number of completed flights departing more than 60 minutes late whose aircraft's previous completed flight arrived more than 60 minutes late; ordered by count DESC, name.",
 """WITH s AS (
  SELECT f.aircraft_id,
         (julianday(f.actual_departure) - julianday(f.scheduled_departure)) * 1440 AS dep_delay,
         LAG((julianday(f.actual_arrival) - julianday(f.scheduled_arrival)) * 1440)
             OVER (PARTITION BY f.aircraft_id ORDER BY f.actual_departure) AS prev_arr_delay
  FROM flights f WHERE f.status = 'completed'
)
SELECT al.name AS airline_name, COUNT(*) AS knock_on_delays
FROM s JOIN aircraft a ON a.aircraft_id = s.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
WHERE s.dep_delay > 60 AND s.prev_arr_delay > 60
GROUP BY al.airline_id, al.name ORDER BY knock_on_delays DESC, airline_name"""),
("H33", ["relational division", "COUNT DISTINCT", "HAVING"], "Columns: customer_id, name of customers whose non-cancelled shipments went to every cargo-hub airport (as destination); ordered by customer_id.",
 """SELECT c.customer_id, c.name
FROM customers c JOIN shipments s ON s.customer_id = c.customer_id JOIN airports a ON a.airport_id = s.destination_airport_id
WHERE s.status <> 'cancelled' AND a.is_cargo_hub = 1
GROUP BY c.customer_id, c.name
HAVING COUNT(DISTINCT a.airport_id) = (SELECT COUNT(*) FROM airports WHERE is_cargo_hub = 1) ORDER BY c.customer_id"""),
("H34", ["MAX per group", "date arithmetic", "LIMIT"], f"Columns: tail_number, end of its latest completed maintenance, days from that end to {AS_OF} (integer); active aircraft only; the 5 with the most days, ties by tail_number.",
 f"""SELECT a.tail_number, MAX(m.end_time) AS last_maintenance_end,
       CAST(julianday('{AS_OF}') - julianday(MAX(m.end_time)) AS INTEGER) AS days_since_maintenance
FROM aircraft a JOIN maintenance_records m ON m.aircraft_id = a.aircraft_id
WHERE a.status = 'active' AND m.status = 'completed'
GROUP BY a.aircraft_id, a.tail_number ORDER BY days_since_maintenance DESC, a.tail_number LIMIT 5"""),
("H35", ["window AVG", "difference to overall", "LIMIT"], "Columns: iata_code, average fuel price per litre at that airport (rounded 4), difference from the average price over all uplifts (rounded 4); the 5 most expensive airports.",
 """WITH p AS (SELECT airport_id, AVG(price_usd_per_litre) AS avg_price FROM fuel_uplifts GROUP BY airport_id)
SELECT a.iata_code, ROUND(p.avg_price, 4) AS avg_price_usd_per_litre,
       ROUND(p.avg_price - (SELECT AVG(price_usd_per_litre) FROM fuel_uplifts), 4) AS diff_vs_network
FROM p JOIN airports a ON a.airport_id = p.airport_id ORDER BY p.avg_price DESC, a.iata_code LIMIT 5"""),
("H36", ["MAX", "GROUP BY", "LIMIT"], "Columns: employee_number, crew_rank, longest rest between two consecutive duties in hours (MAX(rest_minutes_before)/60, rounded 1); the 5 longest, ties by employee_number.",
 """SELECT m.employee_number, m.crew_rank, ROUND(MAX(ca.rest_minutes_before) / 60.0, 1) AS longest_rest_hours
FROM crew_assignments ca JOIN crew_members m ON m.crew_member_id = ca.crew_member_id
GROUP BY m.crew_member_id, m.employee_number, m.crew_rank
ORDER BY MAX(ca.rest_minutes_before) DESC, m.employee_number LIMIT 5"""),
("H37", ["multi-hop join", "date arithmetic", "GROUP BY"], "Columns: origin iata_code, number of cleared export declarations cleared less than 2 hours before the shipment's leg-1 actual departure; airports with none omitted; ordered by count DESC, iata_code.",
 """SELECT a.iata_code, COUNT(*) AS last_minute_clearances
FROM customs_declarations d
JOIN flight_cargo fc ON fc.shipment_id = d.shipment_id AND fc.leg_number = 1
JOIN flights f ON f.flight_id = fc.flight_id
JOIN airports a ON a.airport_id = f.origin_airport_id
WHERE d.declaration_type = 'export' AND d.status = 'cleared' AND f.status = 'completed'
  AND (julianday(f.actual_departure) - julianday(d.cleared_at)) * 24 < 2
GROUP BY a.airport_id, a.iata_code ORDER BY last_minute_clearances DESC, a.iata_code"""),
("H38", ["window SUM", "cumulative percentage"], "Columns: commodity_category, declared value of its non-cancelled shipments (rounded 2), cumulative share of the total in percent when categories are ordered by value DESC (rounded 2); ordered by value DESC.",
 """WITH v AS (SELECT commodity_category, SUM(declared_value_usd) AS value FROM shipments WHERE status <> 'cancelled' GROUP BY commodity_category)
SELECT commodity_category, ROUND(value, 2) AS declared_value_usd,
       ROUND(100.0 * SUM(value) OVER (ORDER BY value DESC) / SUM(value) OVER (), 2) AS cumulative_share_pct
FROM v ORDER BY value DESC"""),
("H39", ["CTE", "ROW_NUMBER", "HAVING"], "Columns: customer name, most frequent destination iata_code of their non-cancelled shipments, shipments to it; customers with at least 60 non-cancelled shipments; ties by iata_code; ordered by customer_id.",
 """WITH c AS (
  SELECT s.customer_id, a.iata_code, COUNT(*) AS n
  FROM shipments s JOIN airports a ON a.airport_id = s.destination_airport_id
  WHERE s.status <> 'cancelled' GROUP BY s.customer_id, a.iata_code
), r AS (
  SELECT c.*, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY n DESC, iata_code) AS rn,
         SUM(n) OVER (PARTITION BY customer_id) AS total
  FROM c
)
SELECT cu.name, r.iata_code AS top_destination, r.n AS shipments
FROM r JOIN customers cu ON cu.customer_id = r.customer_id
WHERE r.rn = 1 AND r.total >= 60 ORDER BY r.customer_id"""),
("H40", ["self-join", "date arithmetic", "multi-hop join"], "Columns: customer_type, invoices paid in exactly two payments, average days between the first and second payment (rounded 1); ordered by customer_type.",
 """WITH two AS (
  SELECT invoice_id, MIN(payment_date) AS first_pay, MAX(payment_date) AS second_pay
  FROM payments GROUP BY invoice_id HAVING COUNT(*) = 2
)
SELECT c.customer_type, COUNT(*) AS two_part_invoices,
       ROUND(AVG(julianday(t.second_pay) - julianday(t.first_pay)), 1) AS avg_days_between
FROM two t JOIN invoices i ON i.invoice_id = t.invoice_id JOIN shipments s ON s.shipment_id = i.shipment_id
JOIN customers c ON c.customer_id = s.customer_id
GROUP BY c.customer_type ORDER BY c.customer_type"""),
]

# ------------------------------------------------------------------ phrasings: id -> (casual, schema_aware, business_executive, vague)
TALK_EASY = {
"E01": ("How many of our airports are cargo hubs?",
        "Count the rows in [[airports]] where [[airports.is_cargo_hub]] = 1.",
        "For the network overview, how many cargo hub stations do we operate through?",
        "How many hubs are there?"),
"E02": ("Which airports have a night flight curfew? Just give me their codes.",
        "List [[airports.iata_code]] from [[airports]] where [[airports.night_curfew]] = 1, sorted by code.",
        "Which stations in our network operate under a night curfew? List the airport codes for the ops risk register.",
        "Where can't we fly at night?"),
"E03": ("Which airlines are in the CargoLink alliance?",
        "Return [[airlines.name]] from [[airlines]] where [[airlines.alliance]] = 'CargoLink', sorted by name.",
        "Which carriers belong to the CargoLink alliance partnership?",
        "Who's in CargoLink?"),
"E04": ("Which aircraft models are made by Airbus?",
        "Select [[aircraft_types.model]] from [[aircraft_types]] where [[aircraft_types.manufacturer]] = 'Airbus'.",
        "Which freighter models in our fleet mix are sourced from Airbus?",
        "Airbus models?"),
"E05": ("How many of the planes are leased instead of owned?",
        "How many rows in [[aircraft]] have [[aircraft.ownership]] = 'leased'?",
        "How many airframes in the fleet are held on lease contracts?",
        "How many leased ones do we have?"),
"E06": ("Which planes aren't in active service right now, and what's their status?",
        "List [[aircraft.tail_number]] and [[aircraft.status]] from [[aircraft]] where [[aircraft.status]] is not 'active'.",
        "Which airframes are currently out of service, and are they in maintenance or retired?",
        "Which planes are out?"),
"E07": ("How many customers are there in each loyalty tier?",
        "Count rows of [[customers]] grouped by [[customers.loyalty_tier]].",
        "What does the customer base look like by loyalty tier? Give me the headcount per tier.",
        "Customer tiers breakdown?"),
"E08": ("Which customers are based in Germany, and in which city?",
        "Select [[customers.name]] and [[customers.city]] from [[customers]] where [[customers.country]] = 'Germany'.",
        "List our German accounts together with their home city.",
        "German customers?"),
"E09": ("How many warehouses do we have of each type?",
        "Count rows of [[warehouses]] grouped by [[warehouses.warehouse_type]].",
        "How is our warehouse footprint split across facility types?",
        "Warehouses by type?"),
"E10": ("How much floor space do the cold-chain warehouses have in total?",
        "Sum [[warehouses.floor_area_m2]] in [[warehouses]] where [[warehouses.warehouse_type]] = 'cold_chain'.",
        "What is our total cold-chain warehouse footprint in square metres?",
        "How big is the cold chain space?"),
"E11": ("How many captains are currently active?",
        "Count rows in [[crew_members]] with [[crew_members.crew_rank]] = 'captain' and [[crew_members.is_active]] = 1.",
        "What is our active captain headcount?",
        "How many captains are working for us?"),
"E12": ("On average, how many flight hours do our first officers have?",
        "Average [[crew_members.total_flight_hours]] over [[crew_members]] rows with [[crew_members.crew_rank]] = 'first_officer', rounded to 1 decimal.",
        "What is the average experience level, in flight hours, of our first officer pool?",
        "How experienced are the first officers?"),
"E13": ("How many charter flights are there?",
        "Count rows in [[flights]] where [[flights.flight_type]] = 'charter'.",
        "How many charter flights are in the programme, all statuses included?",
        "Charters, how many?"),
"E14": ("What's the longest flight distance we have, in km?",
        "Return MAX([[flights.distance_km]]) from [[flights]].",
        "What is the longest sector length in our flight programme, in kilometres?",
        "Longest flight?"),
"E15": ("How many flights got cancelled because of technical problems?",
        "Count [[flights]] with [[flights.status]] = 'cancelled' and [[flights.cancellation_reason]] = 'technical'.",
        "How many cancellations were driven by technical issues?",
        "Technical cancellations?"),
"E16": ("How many flights had a thunderstorm at departure?",
        "Count rows in [[flights]] where [[flights.weather_at_departure]] = 'thunderstorm'.",
        "How many flights were exposed to thunderstorm conditions at departure?",
        "How many thunderstorm flights?"),
"E17": ("How many crew duties needed a hotel stay?",
        "Count rows in [[crew_assignments]] with [[crew_assignments.hotel_required]] = 1.",
        "How many crew assignments triggered a hotel requirement?",
        "Hotel nights?"),
"E18": ("How many times was a plane grounded unexpectedly (AOG)?",
        "Count rows in [[maintenance_records]] where [[maintenance_records.is_aog]] = 1.",
        "How many aircraft-on-ground events have we recorded?",
        "How many AOGs?"),
"E19": ("How much did we spend on parts for finished unscheduled repairs?",
        "Sum [[maintenance_records.parts_cost_usd]] over [[maintenance_records]] where [[maintenance_records.check_type]] = 'unscheduled' and [[maintenance_records.status]] = 'completed', rounded to 2 decimals.",
        "What was the total parts spend on completed unscheduled maintenance, in USD?",
        "Parts cost for unscheduled work?"),
"E20": ("How many times was fuel delivered by truck?",
        "Count rows in [[fuel_uplifts]] where [[fuel_uplifts.delivery_method]] = 'truck'.",
        "How many fuel uplifts relied on truck delivery rather than hydrant?",
        "Truck fuelling count?"),
"E21": ("What's the average fuel density we got, in kg per litre?",
        "Average [[fuel_uplifts.density_kg_per_l]] over [[fuel_uplifts]], rounded to 3 decimals.",
        "What is the average fuel density across all uplifts?",
        "Typical fuel density?"),
"E22": ("How many litres of Jet A did we load in total?",
        "Sum [[fuel_uplifts.quantity_litres]] in [[fuel_uplifts]] where [[fuel_uplifts.fuel_type]] = 'Jet A'.",
        "What is our total Jet A volume uplifted, in litres?",
        "How much Jet A?"),
"E23": ("How many express shipments are there?",
        "Count rows in [[shipments]] where [[shipments.service_level]] = 'express'.",
        "How many bookings came in on the express product?",
        "Express count?"),
"E24": ("What's the heaviest shipment we've had, in kg?",
        "Return MAX([[shipments.total_weight_kg]]) from [[shipments]].",
        "What is the largest single consignment weight on record?",
        "Heaviest one?"),
"E25": ("How many shipments need temperature control?",
        "Count rows in [[shipments]] where [[shipments.is_temperature_controlled]] = 1.",
        "How many consignments fall into our temperature-controlled product?",
        "How many cool shipments?"),
"E26": ("What's the average declared value of an electronics shipment?",
        "Average [[shipments.declared_value_usd]] for [[shipments]] with [[shipments.commodity_category]] = 'electronics', rounded to 2 decimals.",
        "What is the average declared value per electronics consignment, in USD?",
        "How valuable are electronics shipments?"),
"E27": ("How many shipment legs were loaded on the lower deck?",
        "Count rows in [[flight_cargo]] where [[flight_cargo.deck]] = 'lower'.",
        "How many cargo legs used lower-deck capacity?",
        "Lower deck loads?"),
"E28": ("How many shipment legs went as loose bulk cargo?",
        "Count rows in [[flight_cargo]] where [[flight_cargo.uld_type]] = 'BULK'.",
        "How many legs were handled as bulk rather than in a ULD?",
        "How much bulk?"),
"E29": ("How many invoices were sent by EDI?",
        "Count rows in [[invoices]] where [[invoices.sent_via]] = 'edi'.",
        "How many invoices went out through the EDI channel?",
        "EDI invoices?"),
"E30": ("How much discount have we given on invoices in total?",
        "Sum [[invoices.discount_usd]] over [[invoices]], rounded to 2 decimals.",
        "What is the total value of discounts granted on our invoices, in USD?",
        "Total discounts?"),
"E31": ("How many payments were made by credit card?",
        "Count rows in [[payments]] where [[payments.method]] = 'credit_card'.",
        "How many customer payments came in via credit card?",
        "Card payments?"),
"E32": ("How many payments came in euros, and how many euros was that in total?",
        "Count rows in [[payments]] with [[payments.original_currency]] = 'EUR' and sum their [[payments.original_amount]], rounded to 2 decimals.",
        "What is our EUR-denominated collection volume: number of payments and total euros received?",
        "Euro payments?"),
"E33": ("How many incidents were there at each severity level?",
        "Count rows in [[incidents]] grouped by [[incidents.severity]].",
        "What is the incident profile by severity level?",
        "Incidents by severity?"),
"E34": ("How many incidents are still not resolved?",
        "Count rows in [[incidents]] where [[incidents.resolved]] = 0.",
        "How many incident cases remain open?",
        "Open incidents?"),
"E35": ("Which insurance claims were rejected? Give me the claim numbers.",
        "List [[insurance_claims.claim_number]] from [[insurance_claims]] where [[insurance_claims.status]] = 'rejected'.",
        "Which claim references were declined by insurers?",
        "Rejected claims?"),
"E36": ("What's the average amount people claim on insurance?",
        "Average [[insurance_claims.claimed_amount_usd]] over [[insurance_claims]], rounded to 2 decimals.",
        "What is the average claim size we file with insurers, in USD?",
        "Typical claim amount?"),
"E37": ("How many import declarations are being held by customs?",
        "Count rows in [[customs_declarations]] with [[customs_declarations.declaration_type]] = 'import' and [[customs_declarations.status]] = 'held'.",
        "How many inbound customs entries are currently on hold?",
        "Customs holds?"),
"E38": ("How many customs declarations needed an inspection?",
        "Count rows in [[customs_declarations]] where [[customs_declarations.inspection_required]] = 1.",
        "How many customs filings were selected for physical inspection?",
        "Inspections?"),
"E39": ("How many shipments were handed over to the receiver (DLV scans)?",
        "Count rows in [[tracking_events]] where [[tracking_events.event_code]] = 'DLV'.",
        "How many proof-of-delivery scans have we recorded?",
        "Deliveries?"),
"E40": ("What's the warmest temperature reading we've recorded on a shipment?",
        "Return MAX([[tracking_events.temperature_c]]) from [[tracking_events]].",
        "What is the highest temperature reading logged across our cold-chain tracking?",
        "Hottest reading?"),
}

TALK_MODERATE = {
"M01": ("How many planes does each airline have? Include every airline, biggest fleet first.",
        "Join [[airlines]] to [[aircraft]] on [[aircraft.airline_id]] and count aircraft per [[airlines.name]], keeping airlines without aircraft; order by count descending, then name.",
        "Give me the fleet size per carrier, largest first.",
        "Fleet per airline?"),
"M02": ("How many active planes do we have of each model?",
        "Count [[aircraft]] with [[aircraft.status]] = 'active' per [[aircraft_types.model]], joining on [[aircraft.type_id]]; order by model.",
        "What is the active fleet count by aircraft type?",
        "Active planes by model?"),
"M03": ("How many completed flights took off from Istanbul (IST)?",
        "Count [[flights]] with [[flights.status]] = 'completed' whose [[flights.origin_airport_id]] matches the [[airports]] row with [[airports.iata_code]] = 'IST'.",
        "What is our completed departure volume out of IST?",
        "How busy was IST?"),
"M04": ("What are the 5 routes with the most completed flights? Show from, to and the count.",
        "Join [[flights]] to [[airports]] twice (origin and destination), count completed flights per origin and destination [[airports.iata_code]], and return the top 5.",
        "Which five directed lanes carried the most completed flights?",
        "Top routes?"),
"M05": ("On average, how many minutes late does each airline arrive on completed flights?",
        "For [[flights]] with [[flights.status]] = 'completed', average ([[flights.actual_arrival]] - [[flights.scheduled_arrival]]) in minutes per [[airlines.name]] (via [[aircraft]]), rounded to 1 decimal, highest first.",
        "What is the average arrival delay in minutes per carrier, as an on-time performance KPI?",
        "Which airline is the latest?"),
"M06": ("How many flights did each airline cancel?",
        "Count [[flights]] with [[flights.status]] = 'cancelled' per [[airlines.name]], joining through [[aircraft]]; order by count descending.",
        "Show cancellation volume by carrier.",
        "Cancellations per airline?"),
"M07": ("How many tonnes of CO2 did each airline's flights produce?",
        "Sum [[fuel_uplifts.co2_emissions_kg]] / 1000 per [[airlines.name]], joining [[fuel_uplifts]] -> [[flights]] -> [[aircraft]] -> [[airlines]], rounded to 1 decimal.",
        "What is each carrier's carbon footprint in tonnes of CO2 for the sustainability report?",
        "Emissions by airline?"),
"M08": ("What's the average fuel price per litre in each region?",
        "Average [[fuel_uplifts.price_usd_per_litre]] per [[airports.region]] of the uplift airport, rounded to 4 decimals.",
        "How do fuel prices per litre compare across our regions?",
        "Where's fuel expensive?"),
"M09": ("Which airports have 4 or more warehouses, and how many?",
        "Count [[warehouses]] per [[airports.iata_code]] (join on [[warehouses.airport_id]]) and keep airports with COUNT >= 4.",
        "Which stations have a large warehouse footprint of at least four facilities?",
        "Airports with lots of warehouses?"),
"M10": ("Which airports have more than one bonded warehouse?",
        "Count [[warehouses]] with [[warehouses.is_bonded]] = 1 per [[airports.iata_code]] and keep counts above 1.",
        "At which stations do we have more than one customs-bonded facility?",
        "Airports with several bonded warehouses?"),
"M11": ("How many active crew members are based at each airport?",
        "Count [[crew_members]] with [[crew_members.is_active]] = 1 per base airport [[airports.iata_code]] (via [[crew_members.base_airport_id]]), most first.",
        "What is our active crew headcount per crew base?",
        "Crew per base?"),
"M12": ("What's the average per diem for each crew role?",
        "Average [[crew_assignments.per_diem_usd]] grouped by [[crew_assignments.duty_role]], rounded to 2 decimals.",
        "What is our average per diem cost per duty role?",
        "Per diems by role?"),
"M13": ("How many hours did each airline actually fly on completed flights?",
        "Sum ([[flights.actual_arrival]] - [[flights.actual_departure]]) in hours for completed [[flights]] per [[airlines.name]], rounded to 1 decimal.",
        "What is the total block-hour output per carrier?",
        "Flying hours per airline?"),
"M14": ("For finished maintenance, how many jobs and how much money per type of check?",
        "For [[maintenance_records]] with [[maintenance_records.status]] = 'completed', count rows and sum [[maintenance_records.parts_cost_usd]] + [[maintenance_records.labor_cost_usd]] per [[maintenance_records.check_type]].",
        "Break down completed maintenance spend and volume by check type, most expensive first.",
        "Maintenance cost by check?"),
"M15": ("Which planes have never had any maintenance logged?",
        "Return [[aircraft.tail_number]] for [[aircraft]] with no matching row in [[maintenance_records]].",
        "Which airframes have no maintenance history in our records?",
        "Planes without maintenance?"),
"M16": ("Which customers sent more than 100 shipments (not counting cancelled ones)?",
        "Count non-cancelled [[shipments]] per [[customers.name]] and [[customers.country]], keeping counts above 100.",
        "Who are our high-volume accounts with over 100 active shipments?",
        "Biggest customers?"),
"M17": ("For delivered shipments, what's the average chargeable weight per type of goods?",
        "Average [[shipments.chargeable_weight_kg]] per [[shipments.commodity_category]] where [[shipments.status]] = 'delivered', rounded to 1 decimal.",
        "What is the average billable weight per delivered consignment by commodity?",
        "Average weight by commodity?"),
"M18": ("How much did we invoice in each sales region?",
        "Sum [[invoices.amount_usd]] per [[customers.sales_region]], joining [[invoices]] -> [[shipments]] -> [[customers]], rounded to 2 decimals.",
        "What is invoiced revenue by sales region?",
        "Revenue by region?"),
"M19": ("How many dangerous-goods shipments start at each airport?",
        "Count [[shipments]] with [[shipments.is_dangerous_goods]] = 1 per origin [[airports.iata_code]], most first.",
        "Where does our dangerous-goods volume originate?",
        "DG by airport?"),
"M20": ("How many payments and how much money came in per payment method?",
        "Count [[payments]] and sum [[payments.amount_usd]] grouped by [[payments.method]].",
        "Show collections by payment channel: transaction count and USD value.",
        "Payments by method?"),
"M21": ("How many paid invoices went out through each sending channel?",
        "Count [[invoices]] with [[invoices.status]] = 'paid' grouped by [[invoices.sent_via]].",
        "How do fully settled invoices split across delivery channels?",
        "Paid invoices by channel?"),
"M22": ("How many days after the invoice do people pay, on average, for each payment method?",
        "Average ([[payments.payment_date]] - [[invoices.issued_date]]) in days per [[payments.method]], joining on [[payments.invoice_id]], rounded to 1 decimal.",
        "What is our average days-to-collect per payment method?",
        "How fast do people pay?"),
"M23": ("Which customers have 20 or more unpaid invoices?",
        "Count [[invoices]] with [[invoices.status]] = 'unpaid' per [[customers.name]] (via [[shipments]]) and keep counts >= 20.",
        "Which accounts carry at least 20 unpaid invoices?",
        "Who owes us the most invoices?"),
"M24": ("Which 5 airports had the most incidents reported?",
        "Count [[incidents]] per [[airports.iata_code]] via [[incidents.airport_id]] and return the top 5.",
        "Which five stations are our incident hotspots?",
        "Problem airports?"),
"M25": ("How many incidents happened for each type of goods?",
        "Count [[incidents]] per [[shipments.commodity_category]], joining [[incidents]] -> [[flight_cargo]] -> [[shipments]].",
        "What is the incident count by commodity line?",
        "Incidents by goods type?"),
"M26": ("For each insurer, how many claims were paid out and for how much?",
        "For [[insurance_claims]] with [[insurance_claims.status]] = 'paid', count rows and sum [[insurance_claims.approved_amount_usd]] per [[insurance_claims.insurer_name]].",
        "What has each insurer paid out to us: number of settled claims and USD amount?",
        "Payouts by insurer?"),
"M27": ("For each kind of insurance coverage, how many claims were there and what percent got rejected?",
        "Per [[insurance_claims.coverage_type]], count [[insurance_claims]] and compute the percentage with [[insurance_claims.status]] = 'rejected', rounded to 1 decimal.",
        "What is the claim rejection rate by coverage type?",
        "Which coverage gets rejected more?"),
"M28": ("How much import duty was charged for each type of goods?",
        "Sum [[customs_declarations.duty_amount_usd]] for [[customs_declarations.declaration_type]] = 'import' per [[shipments.commodity_category]], rounded to 2 decimals.",
        "What is our import duty exposure by commodity?",
        "Duty by goods?"),
"M29": ("How many imports did each customs broker get cleared?",
        "Count [[customs_declarations]] with [[customs_declarations.declaration_type]] = 'import' and [[customs_declarations.status]] = 'cleared' per [[customs_declarations.broker_name]].",
        "Rank our customs brokers by cleared import volume.",
        "Busiest brokers?"),
"M30": ("In countries with at least 100 cleared exports, how long does export clearance take on average, in hours?",
        "For cleared exports in [[customs_declarations]], average ([[customs_declarations.cleared_at]] - [[customs_declarations.submitted_at]]) in hours per [[customs_declarations.customs_country]], keeping countries with at least 100 rows.",
        "What is the average export clearance lead time by country, for countries with meaningful volume (100+)?",
        "Slowest export customs?"),
"M31": ("How many shipments were received from shippers at each kind of warehouse?",
        "Count [[tracking_events]] with [[tracking_events.event_code]] = 'RCS' per [[warehouses.warehouse_type]], joining on [[tracking_events.warehouse_id]].",
        "How is inbound acceptance volume split across warehouse types?",
        "Acceptance by warehouse type?"),
"M32": ("How many pieces does a shipment have on average for each service level?",
        "Average [[shipments.pieces]] grouped by [[shipments.service_level]], rounded to 2 decimals.",
        "What is the average piece count per consignment by product?",
        "Pieces per service?"),
"M33": ("How many flights is each plane scheduled for in December 2025?",
        "Count [[flights]] with [[flights.scheduled_departure]] in December 2025 per [[aircraft.tail_number]].",
        "What does December 2025 utilisation look like per airframe, in number of flights?",
        "December flights per plane?"),
"M34": ("On flights that carry cargo, how many shipments are on board on average, per plane model?",
        "Count [[flight_cargo]] rows per [[flight_cargo.flight_id]], then average those counts per [[aircraft_types.model]], rounded to 2 decimals.",
        "What is the average consolidation level, shipments per loaded flight, by aircraft type?",
        "Shipments per flight?"),
"M35": ("How many kilos were flown on the main deck versus the lower deck?",
        "Sum [[shipments.total_weight_kg]] for [[flight_cargo]] rows with [[flight_cargo.leg_status]] = 'flown', grouped by [[flight_cargo.deck]].",
        "How is flown tonnage split between main deck and lower deck, in kg?",
        "Main vs lower deck?"),
"M36": ("For each delay code, how many flights and how many minutes late on average at departure?",
        "Group [[flights]] with a non-null [[flights.delay_code]] by code; count them and average ([[flights.actual_departure]] - [[flights.scheduled_departure]]) in minutes.",
        "Give me the delay-code analysis: frequency and average departure delay per code.",
        "Delay reasons?"),
"M37": ("How many customers and how much total credit limit do we have in each sales region?",
        "Group [[customers]] by [[customers.sales_region]]; count rows and sum [[customers.credit_limit_usd]].",
        "What is our credit exposure by sales region: accounts and total credit lines?",
        "Credit by region?"),
"M38": ("How many active captains and first officers are qualified to fly the 747-8F?",
        "Count active [[crew_members]] per [[crew_members.crew_rank]] whose [[crew_members.type_rating_id]] points to the [[aircraft_types]] row with [[aircraft_types.model]] = '747-8F'.",
        "What is our 747-8F qualified pilot pool by rank?",
        "Who can fly the 747?"),
"M39": ("Which airports don't have a cold-chain warehouse?",
        "Return [[airports.iata_code]] for [[airports]] with no [[warehouses]] row of [[warehouses.warehouse_type]] = 'cold_chain'.",
        "Where are the gaps in our cold-chain warehouse coverage?",
        "Airports without cold storage?"),
"M40": ("How many litres of fuel did each supplier deliver?",
        "Sum [[fuel_uplifts.quantity_litres]] grouped by [[fuel_uplifts.supplier_name]], largest first.",
        "What is our fuel volume by supplier?",
        "Fuel suppliers?"),
}

TALK_HARD = {
"H01": ("For each airline, which plane flew the most completed flights, and how many?",
        "Per [[airlines.name]], find the [[aircraft.tail_number]] with the most [[flights]] where [[flights.status]] = 'completed' (ties: smaller tail number), with the count.",
        "Which airframe is the workhorse of each carrier, by completed flights?",
        "Each airline's busiest plane?"),
"H02": ("For each airport, which airline landed there most often on completed flights?",
        "For each destination [[airports.iata_code]], return the [[airlines.name]] with the most completed [[flights]] arriving there (ties: airline name) and the count.",
        "Who is the dominant carrier at each station by completed arrivals?",
        "Top airline per airport?"),
"H03": ("How much did we invoice each month in 2025, and what's the running total over the year?",
        "Group [[invoices]] issued in 2025 by month of [[invoices.issued_date]]; sum [[invoices.amount_usd]] and add a running SUM over months.",
        "Show monthly billed revenue for 2025 with a year-to-date cumulative line.",
        "Revenue over the year?"),
"H04": ("How many flights were completed each month, and how much did that go up or down from the month before?",
        "Count completed [[flights]] per month of [[flights.actual_departure]] and compute the difference to the previous month with LAG.",
        "Give me completed flight volume per month with the month-over-month change.",
        "How did flights change month to month?"),
"H05": ("Which 5 planes have the shortest average time on the ground between completed flights?",
        "For each aircraft, order completed [[flights]] by [[flights.actual_departure]], take each departure minus the previous [[flights.actual_arrival]] in hours, average per [[aircraft.tail_number]] and return the 5 smallest.",
        "Which five airframes have the fastest average turnaround between completed flights?",
        "Quickest turnarounds?"),
"H06": ("Which customers make up more than 4% of everything we invoiced, and what's their share?",
        "Sum [[invoices.amount_usd]] per [[customers.name]] (via [[shipments]]), divide by the total of all invoices, and keep customers above 4%.",
        "Which accounts each contribute over 4% of total invoiced revenue? Show revenue and share.",
        "Who are the key accounts by revenue share?"),
"H07": ("Rank the airports by how many tonnes of cargo flew out of them, and show the top 5 ranks.",
        "Sum [[shipments.total_weight_kg]] / 1000 for flown [[flight_cargo]] legs per origin airport of the [[flights]], DENSE_RANK them by tonnes, and keep ranks 1 to 5.",
        "Give me the outbound tonnage league table for our top 5 stations.",
        "Biggest export airports?"),
"H08": ("For each plane model, how many completed flights were more than half full by volume?",
        "Sum [[shipments.total_volume_m3]] per flight over [[flight_cargo]], then count completed [[flights]] whose sum exceeds 0.5 x [[aircraft_types.max_volume_m3]], per [[aircraft_types.model]].",
        "How many completed flights per aircraft type exceeded 50% volumetric load factor?",
        "Which models fly half full?"),
"H09": ("Which planes have landed at every single cargo hub airport?",
        "Return [[aircraft.tail_number]] whose completed [[flights]] reached, as destination, every [[airports]] row with [[airports.is_cargo_hub]] = 1.",
        "Which airframes have full hub-network coverage on completed flights?",
        "Planes that have been everywhere?"),
"H10": ("In which countries did import taxes (duty plus VAT) go above 20% of the goods value, and how often?",
        "Count import rows in [[customs_declarations]] where [[customs_declarations.duty_amount_usd]] + [[customs_declarations.vat_amount_usd]] > 0.2 x [[customs_declarations.customs_value_usd]], per [[customs_declarations.customs_country]].",
        "In which markets does the import tax burden exceed 20% of customs value, and on how many entries?",
        "Where are import taxes high?"),
"H11": ("Which 3 warehouses keep delivered goods the longest between arriving from the flight and handing them over?",
        "Join [[tracking_events]] RCF rows to the same shipment's DLV row, average the hours in between per [[warehouses.warehouse_code]] of the RCF event, keep warehouses with at least 20 shipments and return the 3 longest.",
        "Which three warehouses have the longest import dwell time from flight arrival to consignee delivery?",
        "Slowest delivery warehouses?"),
"H12": ("At which 5 airports do shipments wait the longest between being dropped off and flying out?",
        "Per shipment take the first RCS and first DEP [[tracking_events.event_time]], average the gap in hours per origin [[airports.iata_code]] of the [[shipments]], and return the 5 longest.",
        "Which five origin stations have the longest acceptance-to-departure lead time?",
        "Where does cargo sit longest before flying?"),
"H13": ("For each plane model, what was the single most expensive finished maintenance job?",
        "Per [[aircraft_types.model]], return the completed [[maintenance_records]] row with the highest [[maintenance_records.parts_cost_usd]] + [[maintenance_records.labor_cost_usd]]: its [[maintenance_records.work_order_number]] and cost.",
        "What was the costliest completed work order per aircraft type?",
        "Most expensive repair per model?"),
"H14": ("For each airline, what percentage of completed flights left more than 15 minutes late?",
        "Per [[airlines.name]], count completed [[flights]] and the percentage where [[flights.actual_departure]] is more than 15 minutes after [[flights.scheduled_departure]].",
        "What is the departure delay rate (D15) per carrier?",
        "Who's late most often?"),
"H15": ("For each loyalty tier, what's the average discount as a percent of the invoice before discount?",
        "Per [[customers.loyalty_tier]], average 100 x [[invoices.discount_usd]] / ([[invoices.amount_usd]] + [[invoices.discount_usd]]) over [[invoices]], rounded to 2 decimals.",
        "What average discount rate does each loyalty tier actually receive?",
        "Discounts by tier?"),
"H16": ("Which planes took off at more than 95% of their maximum takeoff weight, and how many times?",
        "Count [[flights]] per [[aircraft.tail_number]] where [[flights.takeoff_weight_kg]] > 0.95 x [[aircraft_types.max_takeoff_weight_kg]].",
        "Which airframes are operating close to their structural limit (over 95% of MTOW), and how often?",
        "Heavy takeoffs?"),
"H17": ("For each foreign currency, what was the average exchange rate in the first half of 2025 versus the second half?",
        "For [[payments]] with [[payments.original_currency]] <> 'USD', average [[payments.exchange_rate_to_usd]] for payment dates before 2025-07-01 and from 2025-07-01, per currency.",
        "How did FX rates on our collections move between H1 and H2 2025, by currency?",
        "Exchange rates first vs second half?"),
"H18": ("At which connecting airports did two-leg shipments sit more than 48 hours between flights?",
        "Self-join [[flight_cargo]] legs 1 and 2 of the same shipment, both on completed [[flights]]; count cases where leg 2 [[flights.actual_departure]] - leg 1 [[flights.actual_arrival]] > 48 hours, per connecting [[airports.iata_code]].",
        "Where are transfer shipments missing connections by more than two days?",
        "Long layovers?"),
"H19": ("For each insurer, how many claims were paid and how many days did it take on average from filing to payment?",
        "For paid [[insurance_claims]], count rows and average [[insurance_claims.settlement_date]] - [[insurance_claims.filed_date]] in days per [[insurance_claims.insurer_name]].",
        "Which insurer settles fastest? Show paid claims and average days to settlement.",
        "How quick are insurers?"),
"H20": ("Which captain and first officer pairs flew together on at least 10 completed flights?",
        "Self-join [[crew_assignments]] on [[crew_assignments.flight_id]] (captain row with [[crew_assignments.assignment_status]] = 'completed', first_officer row) and count flights per pair of [[crew_members.employee_number]]; keep pairs with at least 10.",
        "Which cockpit pairings are our most frequent (10+ completed flights together)?",
        "Pilots who always fly together?"),
"H21": ("Which airports had more completed departures in Q4 2025 than in Q3? Show both numbers.",
        "Per origin [[airports.iata_code]], count completed [[flights]] with [[flights.actual_departure]] in July-September and in October-December 2025; keep airports where Q4 > Q3.",
        "Which stations grew outbound completed flights quarter over quarter from Q3 to Q4?",
        "Which airports grew lately?"),
"H22": ("Which customers still have open invoices but haven't paid anything in the last 60 days, and how many invoices are open?",
        "Count [[invoices]] with [[invoices.status]] in ('unpaid', 'partially_paid') per [[customers.name]], keeping customers with no [[payments]] row dated on or after 2025-10-21.",
        "Which accounts have open receivables and no cash received in the past 60 days? That's our collections watch list.",
        "Who stopped paying?"),
"H23": ("For each plane model, how many flights carried both dangerous goods and temperature-controlled cargo?",
        "Count [[flights]] per [[aircraft_types.model]] that have at least one [[flight_cargo]] shipment with [[shipments.is_dangerous_goods]] = 1 and at least one with [[shipments.is_temperature_controlled]] = 1.",
        "How often do we mix dangerous goods and temperature-sensitive cargo on the same flight, by aircraft type?",
        "Flights with mixed risky cargo?"),
"H24": ("If we split all shipments into four equal groups by weight, how many of the heaviest group belong to each type of goods?",
        "Apply NTILE(4) over [[shipments]] ordered by [[shipments.total_weight_kg]] (then [[shipments.shipment_id]]) and count the rows in quartile 4 per [[shipments.commodity_category]].",
        "What is the commodity mix of our heaviest 25% of shipments?",
        "What are the heavy shipments?"),
"H25": ("Among customers with at least 20 shipments, which 5 book most often, measured by average days between bookings?",
        "For customers with >= 20 non-cancelled [[shipments]], compute (MAX - MIN [[shipments.booking_date]]) / (count - 1) in days and return the 5 smallest.",
        "Which five accounts have the highest booking frequency (shortest average interval between bookings)?",
        "Most frequent bookers?"),
"H26": ("Which crew members logged more than 40 block hours on completed duties in November 2025?",
        "Sum [[crew_assignments.block_minutes_credited]] / 60 for completed [[crew_assignments]] with [[crew_assignments.report_time]] in November 2025, per [[crew_members.employee_number]]; keep sums above 40.",
        "Which crew members exceeded 40 credited block hours in November 2025?",
        "Who flew a lot in November?"),
"H27": ("For each loyalty tier, how many shipments were handed over and what share arrived on or before the requested date?",
        "Join [[shipments]] to their DLV [[tracking_events]]; per [[customers.loyalty_tier]] count them and the percentage where the event date <= [[shipments.requested_delivery_date]].",
        "What is our on-time delivery rate by loyalty tier?",
        "Are good customers delivered on time?"),
"H28": ("For each booking month, how many shipments were booked and what share was express?",
        "Group [[shipments]] by month of [[shipments.booking_date]]; count rows and the percentage with [[shipments.service_level]] = 'express'.",
        "Show monthly booking volume and express product share.",
        "Express trend?"),
"H29": ("Which planes flew more hours than the average plane of their own airline?",
        "Sum completed block hours per [[aircraft.tail_number]] from [[flights]] actual times, compare with the average over that airline's aircraft, and return the ones above it with [[airlines.name]].",
        "Which airframes are above their carrier's average utilisation in block hours?",
        "Overworked planes?"),
"H30": ("Which 5 routes with at least 10 loaded completed flights have the highest average load by weight?",
        "Per flight sum [[shipments.total_weight_kg]] over [[flight_cargo]], divide by [[aircraft_types.max_payload_kg]], average per origin/destination [[airports.iata_code]] pair over completed [[flights]], keep pairs with >= 10 flights and return the top 5.",
        "Which five lanes have the best payload load factor (minimum 10 loaded flights)?",
        "Fullest routes?"),
"H31": ("Which customers had at least 4 incidents on their shipments, and how much insurance money was approved for them?",
        "Count [[incidents]] per [[customers.name]] (via [[flight_cargo]] and [[shipments]]), LEFT JOIN [[insurance_claims]] and sum [[insurance_claims.approved_amount_usd]] for approved or paid claims (0 if none); keep customers with >= 4 incidents.",
        "Which accounts are incident-prone (4+ incidents), and what has been approved in claims for them?",
        "Customers with lots of problems?"),
"H32": ("For each airline, how often did a flight leave over an hour late right after the same plane's previous flight arrived over an hour late?",
        "Using LAG over each aircraft's completed [[flights]] by [[flights.actual_departure]], count flights with departure delay > 60 min whose previous flight's arrival delay > 60 min, per [[airlines.name]].",
        "How many knock-on delays (over 60 minutes, caused by a late inbound aircraft) did each carrier suffer?",
        "Delays spreading?"),
"H33": ("Which customers have shipped to every single cargo hub airport?",
        "Return [[customers.customer_id]] and [[customers.name]] whose non-cancelled [[shipments]] have destinations covering every [[airports]] row with [[airports.is_cargo_hub]] = 1.",
        "Which accounts use our entire hub network as destinations?",
        "Customers everywhere?"),
"H34": ("Which 5 active planes have gone the longest since their last finished maintenance?",
        "For active [[aircraft]], take MAX([[maintenance_records.end_time]]) of completed [[maintenance_records]] and the days until 2025-12-20; return the 5 largest.",
        "Which five airframes are longest overdue since their last completed maintenance visit?",
        "Planes due for maintenance?"),
"H35": ("Which 5 airports have the most expensive fuel, and how much above the network average is it?",
        "Average [[fuel_uplifts.price_usd_per_litre]] per [[airports.iata_code]] and subtract the average over all [[fuel_uplifts]]; return the 5 highest.",
        "Which five stations carry the biggest fuel price premium versus our network average?",
        "Expensive fuel places?"),
"H36": ("Which 5 crew members had the longest break between two duties, in hours?",
        "Take MAX([[crew_assignments.rest_minutes_before]]) / 60 per [[crew_members.employee_number]] (with [[crew_members.crew_rank]]) and return the 5 largest.",
        "Which five crew members had the longest gap between duties?",
        "Longest breaks?"),
"H37": ("At which airports did export customs clear less than 2 hours before the plane actually left?",
        "Join cleared export [[customs_declarations]] to the leg-1 [[flight_cargo]] row and its completed [[flights]]; count cases where [[flights.actual_departure]] - [[customs_declarations.cleared_at]] < 2 hours, per origin [[airports.iata_code]].",
        "Where are export clearances landing dangerously close to departure (under 2 hours)?",
        "Last-minute customs?"),
"H38": ("Rank goods types by total declared value and show what share of the total we reach as we add them up.",
        "Sum [[shipments.declared_value_usd]] of non-cancelled [[shipments]] per [[shipments.commodity_category]], order by value descending and add a cumulative percentage with window SUM.",
        "Give me a Pareto view of declared value by commodity with cumulative share.",
        "Which goods matter most by value?"),
"H39": ("For customers with at least 60 shipments, where do they ship to most often?",
        "Per customer with >= 60 non-cancelled [[shipments]], return the destination [[airports.iata_code]] with the most shipments (ties: smaller code) and that count.",
        "What is the primary destination market of each major account (60+ shipments)?",
        "Favourite destinations?"),
"H40": ("For invoices paid in exactly two payments, how many days are there between the two, by type of customer?",
        "Find [[payments]] grouped by [[payments.invoice_id]] with exactly 2 rows; average MAX - MIN [[payments.payment_date]] per [[customers.customer_type]] (via [[invoices]] and [[shipments]]), with the count.",
        "For split payments, how long does the second instalment take by customer segment?",
        "Instalment gaps?"),
}

# ---------------------------------------------------------------------------------------------------------
# Extension (960 questions): base questions E41-E80, M41-M80, H41-H80, written in the same format as above.
# ---------------------------------------------------------------------------------------------------------
EASY += [
("E41", ["filtering", "ORDER BY"], "Column: iata_code of airports with has_24h_customs = 0, ordered by iata_code.",
 "SELECT iata_code FROM airports WHERE has_24h_customs = 0 ORDER BY iata_code"),
("E42", ["filtering", ">=", "ORDER BY"], "Columns: iata_code, runway_count of airports with at least 5 runways; ordered by runway_count DESC, iata_code.",
 "SELECT iata_code, runway_count FROM airports WHERE runway_count >= 5 ORDER BY runway_count DESC, iata_code"),
("E43", ["COUNT", "WHERE"], "One value: tracking events with recorded_by 'customer_portal'.",
 "SELECT COUNT(*) AS portal_events FROM tracking_events WHERE recorded_by = 'customer_portal'"),
("E44", ["filtering", "<", "ORDER BY"], "Columns: name, founded_year of airlines founded before 2000; ordered by founded_year.",
 "SELECT name, founded_year FROM airlines WHERE founded_year < 2000 ORDER BY founded_year"),
("E45", ["filtering"], "Column: name of airlines with is_cargo_only = 0 (they also carry passengers), ordered by name.",
 "SELECT name FROM airlines WHERE is_cargo_only = 0 ORDER BY name"),
("E46", ["ORDER BY", "LIMIT"], "Columns: model, max_payload_kg of the aircraft type with the largest max_payload_kg (one row).",
 "SELECT model, max_payload_kg FROM aircraft_types ORDER BY max_payload_kg DESC LIMIT 1"),
("E47", ["filtering", ">=", "ORDER BY"], "Columns: model, max_range_km of aircraft types with max_range_km of at least 8000; ordered by max_range_km DESC.",
 "SELECT model, max_range_km FROM aircraft_types WHERE max_range_km >= 8000 ORDER BY max_range_km DESC"),
("E48", ["COUNT", "<"], "One value: aircraft with year_manufactured before 2010 (any status).",
 "SELECT COUNT(*) AS aircraft_before_2010 FROM aircraft WHERE year_manufactured < 2010"),
("E49", ["filtering", "AND", "date comparison"], "Columns: tail_number, lessor_name, lease_end_date of leased aircraft whose lease ends before 2030-01-01; ordered by lease_end_date.",
 "SELECT tail_number, lessor_name, lease_end_date FROM aircraft WHERE ownership = 'leased' AND lease_end_date < '2030-01-01' ORDER BY lease_end_date"),
("E50", ["ORDER BY", "LIMIT"], "Columns: tail_number, total_flight_hours of the aircraft with the most total_flight_hours (one row).",
 "SELECT tail_number, total_flight_hours FROM aircraft ORDER BY total_flight_hours DESC LIMIT 1"),
("E51", ["COUNT", "WHERE"], "One value: customers with is_known_shipper = 0.",
 "SELECT COUNT(*) AS unknown_shippers FROM customers WHERE is_known_shipper = 0"),
("E52", ["ORDER BY", "LIMIT"], "Columns: name, credit_limit_usd of the 5 customers with the highest credit_limit_usd; ordered by credit_limit_usd DESC.",
 "SELECT name, credit_limit_usd FROM customers ORDER BY credit_limit_usd DESC LIMIT 5"),
("E53", ["COUNT", "date filtering"], "One value: customers whose created_date is in 2024.",
 "SELECT COUNT(*) AS customers_created_2024 FROM customers WHERE created_date >= '2024-01-01' AND created_date < '2025-01-01'"),
("E54", ["AVG", "ROUND"], "One value: AVG(credit_limit_usd) of customers with loyalty_tier 'platinum', rounded to 2 decimals.",
 "SELECT ROUND(AVG(credit_limit_usd), 2) AS avg_platinum_credit_limit_usd FROM customers WHERE loyalty_tier = 'platinum'"),
("E55", ["filtering", "ORDER BY"], "Column: warehouse_code of warehouses with operates_24h = 0, ordered by warehouse_code.",
 "SELECT warehouse_code FROM warehouses WHERE operates_24h = 0 ORDER BY warehouse_code"),
("E56", ["ORDER BY", "LIMIT"], "Columns: warehouse_code, monthly_rent_usd of the 3 warehouses with the highest monthly_rent_usd; ordered by rent DESC.",
 "SELECT warehouse_code, monthly_rent_usd FROM warehouses ORDER BY monthly_rent_usd DESC LIMIT 3"),
("E57", ["AVG", "AND", "ROUND"], "One value: AVG(duty_rate_pct) of import declarations with customs_country 'Japan', rounded to 2 decimals.",
 "SELECT ROUND(AVG(duty_rate_pct), 2) AS avg_japan_duty_rate_pct FROM customs_declarations WHERE declaration_type = 'import' AND customs_country = 'Japan'"),
("E58", ["COUNT", "AND"], "One value: warehouses with is_bonded = 1 and security_level 'high'.",
 "SELECT COUNT(*) AS bonded_high_security FROM warehouses WHERE is_bonded = 1 AND security_level = 'high'"),
("E59", ["COUNT", "date comparison"], "One value: crew members whose license_expiry_date is before 2026-01-01 (crew without a licence are not counted).",
 "SELECT COUNT(*) AS licences_expiring_2025 FROM crew_members WHERE license_expiry_date < '2026-01-01'"),
("E60", ["ORDER BY", "LIMIT"], "Columns: employee_number, first_name, last_name, hire_date of the crew member hired first (one row).",
 "SELECT employee_number, first_name, last_name, hire_date FROM crew_members ORDER BY hire_date LIMIT 1"),
("E61", ["COUNT", "AND"], "One value: incidents with incident_type 'damage' and root_cause 'packaging'.",
 "SELECT COUNT(*) AS packaging_damage FROM incidents WHERE incident_type = 'damage' AND root_cause = 'packaging'"),
("E62", ["COUNT", "WHERE"], "One value: flights with status 'scheduled' (not yet flown).",
 "SELECT COUNT(*) AS scheduled_flights FROM flights WHERE status = 'scheduled'"),
("E63", ["AVG", "ROUND"], "One value: AVG(distance_km) of completed flights, rounded to 1 decimal.",
 "SELECT ROUND(AVG(distance_km), 1) AS avg_distance_km FROM flights WHERE status = 'completed'"),
("E64", ["COUNT", "WHERE"], "One value: flights with delay_code '93' (any status).",
 "SELECT COUNT(*) AS delay_93_flights FROM flights WHERE delay_code = '93'"),
("E65", ["IN", "ORDER BY"], "Columns: claim_number, claimed_amount_usd of insurance claims with status 'filed' or 'under_review'; ordered by claim_number.",
 "SELECT claim_number, claimed_amount_usd FROM insurance_claims WHERE status IN ('filed', 'under_review') ORDER BY claim_number"),
("E66", ["SUM", "WHERE", "ROUND"], "One value: SUM(per_diem_usd) of crew assignments with duty_role 'loadmaster' (any status), rounded to 2 decimals.",
 "SELECT ROUND(SUM(per_diem_usd), 2) AS loadmaster_per_diem_usd FROM crew_assignments WHERE duty_role = 'loadmaster'"),
("E67", ["COUNT", "WHERE"], "One value: crew assignments with assignment_status 'rostered'.",
 "SELECT COUNT(*) AS rostered_assignments FROM crew_assignments WHERE assignment_status = 'rostered'"),
("E68", ["AVG", "ROUND"], "One value: AVG(block_minutes_credited) of completed crew assignments, rounded to 1 decimal.",
 "SELECT ROUND(AVG(block_minutes_credited), 1) AS avg_block_minutes FROM crew_assignments WHERE assignment_status = 'completed'"),
("E69", ["DISTINCT", "ORDER BY"], "Column: the distinct mro_provider names in maintenance records, ordered by name.",
 "SELECT DISTINCT mro_provider FROM maintenance_records ORDER BY mro_provider"),
("E70", ["SUM", "AND", "ROUND"], "One value: SUM(labor_hours) of completed 'A_check' maintenance, rounded to 1 decimal.",
 "SELECT ROUND(SUM(labor_hours), 1) AS a_check_labor_hours FROM maintenance_records WHERE check_type = 'A_check' AND status = 'completed'"),
("E71", ["filtering", "<>", "ORDER BY"], "Columns: work_order_number, status of maintenance records whose status is not 'completed'; ordered by work_order_number.",
 "SELECT work_order_number, status FROM maintenance_records WHERE status <> 'completed' ORDER BY work_order_number"),
("E72", ["COUNT", ">"], "One value: fuel uplifts with saf_blend_pct greater than 0.",
 "SELECT COUNT(*) AS saf_uplifts FROM fuel_uplifts WHERE saf_blend_pct > 0"),
("E73", ["MAX"], "One value: the largest total_cost_usd of any fuel uplift.",
 "SELECT MAX(total_cost_usd) AS max_fuel_bill_usd FROM fuel_uplifts"),
("E74", ["SUM", "WHERE", "ROUND"], "One value: SUM(total_cost_usd) of fuel uplifts from supplier 'Skyline Fuels', rounded to 2 decimals.",
 "SELECT ROUND(SUM(total_cost_usd), 2) AS skyline_fuel_cost_usd FROM fuel_uplifts WHERE supplier_name = 'Skyline Fuels'"),
("E75", ["COUNT", "WHERE"], "One value: shipments with status 'cancelled'.",
 "SELECT COUNT(*) AS cancelled_shipments FROM shipments WHERE status = 'cancelled'"),
("E76", ["GROUP BY", "IS NOT NULL"], "Columns: dg_class, number of shipments; dangerous-goods shipments only (dg_class not NULL), any status; ordered by dg_class.",
 "SELECT dg_class, COUNT(*) AS shipments FROM shipments WHERE dg_class IS NOT NULL GROUP BY dg_class ORDER BY dg_class"),
("E77", ["SUM", "WHERE"], "One value: SUM(pieces) of shipments with commodity_category 'pharmaceuticals' (any status).",
 "SELECT SUM(pieces) AS pharma_pieces FROM shipments WHERE commodity_category = 'pharmaceuticals'"),
("E78", ["COUNT", "WHERE"], "One value: flight_cargo rows with leg_number = 2 (second legs of connecting shipments).",
 "SELECT COUNT(*) AS second_legs FROM flight_cargo WHERE leg_number = 2"),
("E79", ["COUNT", ">"], "One value: invoices with dg_surcharge_usd greater than 0.",
 "SELECT COUNT(*) AS invoices_with_dg_surcharge FROM invoices WHERE dg_surcharge_usd > 0"),
("E80", ["COUNT", "WHERE"], "One value: payments with is_reconciled = 0.",
 "SELECT COUNT(*) AS unreconciled_payments FROM payments WHERE is_reconciled = 0"),
("E81", ["GROUP BY", "COUNT", "ORDER BY"], "Columns: region, number of airports; ordered by region.",
 "SELECT region, COUNT(*) AS airports FROM airports GROUP BY region ORDER BY region"),
("E82", ["filtering", ">=", "ORDER BY"], "Columns: iata_code, longest_runway_m of airports with longest_runway_m >= 4000; ordered by longest_runway_m DESC, iata_code.",
 "SELECT iata_code, longest_runway_m FROM airports WHERE longest_runway_m >= 4000 ORDER BY longest_runway_m DESC, iata_code"),
("E83", ["filtering", "ORDER BY", "LIMIT"], "Columns: iata_code, annual_cargo_capacity_t of the 3 cargo hub airports (is_cargo_hub = 1) with the largest annual_cargo_capacity_t; ordered by capacity DESC.",
 "SELECT iata_code, annual_cargo_capacity_t FROM airports WHERE is_cargo_hub = 1 ORDER BY annual_cargo_capacity_t DESC LIMIT 3"),
("E84", ["filtering", "ORDER BY"], "Columns: iata_code, name, city of airports in country 'United States'; ordered by iata_code.",
 "SELECT iata_code, name, city FROM airports WHERE country = 'United States' ORDER BY iata_code"),
("E85", ["COUNT", "IS NULL"], "One value: airlines whose alliance is NULL.",
 "SELECT COUNT(*) AS independent_airlines FROM airlines WHERE alliance IS NULL"),
("E86", ["SELECT", "ORDER BY"], "Columns: name, country, headquarters_city of all airlines; ordered by name.",
 "SELECT name, country, headquarters_city FROM airlines ORDER BY name"),
("E87", ["COUNT", "WHERE"], "One value: airlines with alliance 'SkyFreight Alliance'.",
 "SELECT COUNT(*) AS skyfreight_airlines FROM airlines WHERE alliance = 'SkyFreight Alliance'"),
("E88", ["filtering", "ORDER BY"], "Columns: iata_code, icao_code, name of airlines with is_cargo_only = 1; ordered by name.",
 "SELECT iata_code, icao_code, name FROM airlines WHERE is_cargo_only = 1 ORDER BY name"),
("E89", ["ORDER BY"], "Columns: model, main_deck_positions of all aircraft types; ordered by main_deck_positions DESC, model.",
 "SELECT model, main_deck_positions FROM aircraft_types ORDER BY main_deck_positions DESC, model"),
("E90", ["filtering", ">", "ORDER BY"], "Columns: model, wingspan_m of aircraft types with wingspan_m > 60; ordered by wingspan_m DESC, model.",
 "SELECT model, wingspan_m FROM aircraft_types WHERE wingspan_m > 60 ORDER BY wingspan_m DESC, model"),
("E91", ["filtering", "ORDER BY"], "Columns: model, fuel_burn_kg_per_hour of twin-engine aircraft types (engine_count = 2); ordered by fuel_burn_kg_per_hour.",
 "SELECT model, fuel_burn_kg_per_hour FROM aircraft_types WHERE engine_count = 2 ORDER BY fuel_burn_kg_per_hour"),
("E92", ["AVG", "ROUND"], "One value: AVG(cruise_speed_kmh) across all aircraft types, rounded to 1 decimal.",
 "SELECT ROUND(AVG(cruise_speed_kmh), 1) AS avg_cruise_speed_kmh FROM aircraft_types"),
("E93", ["GROUP BY", "COUNT"], "Columns: status, number of aircraft; ordered by status.",
 "SELECT status, COUNT(*) AS aircraft FROM aircraft GROUP BY status ORDER BY status"),
("E94", ["filtering", "ORDER BY"], "Columns: tail_number, year_manufactured of owned aircraft (ownership = 'owned'); ordered by year_manufactured, tail_number.",
 "SELECT tail_number, year_manufactured FROM aircraft WHERE ownership = 'owned' ORDER BY year_manufactured, tail_number"),
("E95", ["COUNT", "WHERE"], "One value: aircraft with status 'active'.",
 "SELECT COUNT(*) AS active_aircraft FROM aircraft WHERE status = 'active'"),
("E96", ["COUNT", "IS NULL"], "One value: aircraft whose last_heavy_check_date is NULL.",
 "SELECT COUNT(*) AS never_heavy_checked FROM aircraft WHERE last_heavy_check_date IS NULL"),
("E97", ["GROUP BY", "COUNT"], "Columns: customer_type, number of customers; ordered by customer_type.",
 "SELECT customer_type, COUNT(*) AS customers FROM customers GROUP BY customer_type ORDER BY customer_type"),
("E98", ["GROUP BY", "AVG", "ROUND"], "Columns: sales_region, AVG(credit_limit_usd) rounded to 2 decimals; ordered by sales_region.",
 "SELECT sales_region, ROUND(AVG(credit_limit_usd), 2) AS avg_credit_limit_usd FROM customers GROUP BY sales_region ORDER BY sales_region"),
("E99", ["filtering", "IS NULL", "ORDER BY"], "Columns: name, country of customers whose website is NULL; ordered by name, country.",
 "SELECT name, country FROM customers WHERE website IS NULL ORDER BY name, country"),
("E100", ["COUNT", "WHERE"], "One value: customers with payment_terms_days = 60.",
 "SELECT COUNT(*) AS net60_customers FROM customers WHERE payment_terms_days = 60"),
("E101", ["MAX"], "One value: the largest credit_limit_usd of any customer.",
 "SELECT MAX(credit_limit_usd) AS max_credit_limit_usd FROM customers"),
("E102", ["ORDER BY", "LIMIT"], "Columns: warehouse_code, capacity_tonnes of the 5 warehouses with the highest capacity_tonnes; ordered by capacity_tonnes DESC.",
 "SELECT warehouse_code, capacity_tonnes FROM warehouses ORDER BY capacity_tonnes DESC LIMIT 5"),
("E103", ["COUNT", "WHERE"], "One value: warehouses with has_dg_area = 1.",
 "SELECT COUNT(*) AS dg_warehouses FROM warehouses WHERE has_dg_area = 1"),
("E104", ["AVG", "IS NOT NULL", "ROUND"], "One value: AVG(min_temperature_c) of warehouses that have a cold room (min_temperature_c IS NOT NULL), rounded to 1 decimal.",
 "SELECT ROUND(AVG(min_temperature_c), 1) AS avg_cold_room_min_c FROM warehouses WHERE min_temperature_c IS NOT NULL"),
("E105", ["GROUP BY", "SUM"], "Columns: security_level, SUM(dock_door_count); ordered by security_level.",
 "SELECT security_level, SUM(dock_door_count) AS total_dock_doors FROM warehouses GROUP BY security_level ORDER BY security_level"),
("E106", ["COUNT", "<"], "One value: warehouses with opened_year before 2000.",
 "SELECT COUNT(*) AS historic_warehouses FROM warehouses WHERE opened_year < 2000"),
("E107", ["GROUP BY", "WHERE", "COUNT"], "Columns: crew_rank, number of active crew members (is_active = 1); ordered by crew_rank.",
 "SELECT crew_rank, COUNT(*) AS active_crew FROM crew_members WHERE is_active = 1 GROUP BY crew_rank ORDER BY crew_rank"),
("E108", ["filtering", "ORDER BY", "LIMIT"], "Columns: employee_number, first_name, last_name, total_flight_hours of the 5 captains (crew_rank = 'captain') with the highest total_flight_hours; ordered by total_flight_hours DESC.",
 "SELECT employee_number, first_name, last_name, total_flight_hours FROM crew_members WHERE crew_rank = 'captain' ORDER BY total_flight_hours DESC LIMIT 5"),
("E109", ["COUNT", "WHERE"], "One value: crew members with is_active = 0.",
 "SELECT COUNT(*) AS inactive_crew FROM crew_members WHERE is_active = 0"),
("E110", ["MIN", "MAX"], "Two values: MIN(seniority_number) and MAX(seniority_number) over all crew members.",
 "SELECT MIN(seniority_number) AS lowest_seniority, MAX(seniority_number) AS highest_seniority FROM crew_members"),
("E111", ["GROUP BY", "COUNT"], "Columns: status, number of flights; ordered by status.",
 "SELECT status, COUNT(*) AS flights FROM flights GROUP BY status ORDER BY status"),
("E112", ["GROUP BY", "WHERE", "COUNT"], "Columns: cancellation_reason, number of cancelled flights; ordered by count DESC, cancellation_reason.",
 "SELECT cancellation_reason, COUNT(*) AS cancelled_flights FROM flights WHERE status = 'cancelled' GROUP BY cancellation_reason ORDER BY cancelled_flights DESC, cancellation_reason"),
("E113", ["AVG", "WHERE", "ROUND"], "One value: AVG(takeoff_weight_kg) of completed flights, rounded to 0 decimals.",
 "SELECT ROUND(AVG(takeoff_weight_kg), 0) AS avg_takeoff_weight_kg FROM flights WHERE status = 'completed'"),
("E114", ["COUNT", "IS NOT NULL"], "One value: flights with a non-NULL delay_code.",
 "SELECT COUNT(*) AS delayed_flights FROM flights WHERE delay_code IS NOT NULL"),
("E115", ["COUNT", "date filtering"], "One value: flights whose scheduled_departure is in Q1 2025 (from 2025-01-01 to before 2025-04-01, any status).",
 "SELECT COUNT(*) AS q1_scheduled_flights FROM flights WHERE scheduled_departure >= '2025-01-01' AND scheduled_departure < '2025-04-01'"),
("E116", ["COUNT", "WHERE"], "One value: crew assignments with is_pilot_flying = 1.",
 "SELECT COUNT(*) AS pilot_flying_duties FROM crew_assignments WHERE is_pilot_flying = 1"),
("E117", ["GROUP BY", "COUNT"], "Columns: duty_role, number of crew assignments; ordered by duty_role.",
 "SELECT duty_role, COUNT(*) AS assignments FROM crew_assignments GROUP BY duty_role ORDER BY duty_role"),
("E118", ["AVG", "IS NOT NULL", "ROUND"], "One value: AVG(rest_minutes_before) where rest_minutes_before is not NULL, rounded to 1 decimal.",
 "SELECT ROUND(AVG(rest_minutes_before), 1) AS avg_rest_minutes FROM crew_assignments WHERE rest_minutes_before IS NOT NULL"),
("E119", ["MAX"], "One value: the highest per_diem_usd across all crew assignments.",
 "SELECT MAX(per_diem_usd) AS max_per_diem_usd FROM crew_assignments"),
("E120", ["GROUP BY", "COUNT"], "Columns: check_type, number of maintenance records; ordered by check_type.",
 "SELECT check_type, COUNT(*) AS work_orders FROM maintenance_records GROUP BY check_type ORDER BY check_type"),
("E121", ["SUM", "WHERE", "ROUND"], "One value: SUM(labor_cost_usd) of completed maintenance records, rounded to 2 decimals.",
 "SELECT ROUND(SUM(labor_cost_usd), 2) AS total_labor_cost_usd FROM maintenance_records WHERE status = 'completed'"),
("E122", ["COUNT", ">"], "One value: maintenance records with deferred_items_count > 0.",
 "SELECT COUNT(*) AS deferred_work_orders FROM maintenance_records WHERE deferred_items_count > 0"),
("E123", ["AVG", "AND", "ROUND"], "One value: AVG(labor_hours) of completed 'B_check' maintenance records, rounded to 1 decimal.",
 "SELECT ROUND(AVG(labor_hours), 1) AS avg_b_check_hours FROM maintenance_records WHERE check_type = 'B_check' AND status = 'completed'"),
("E124", ["GROUP BY", "COUNT"], "Columns: delivery_method, number of fuel uplifts; ordered by delivery_method.",
 "SELECT delivery_method, COUNT(*) AS uplifts FROM fuel_uplifts GROUP BY delivery_method ORDER BY delivery_method"),
("E125", ["GROUP BY", "SUM", "ROUND"], "Columns: supplier_name, SUM(total_cost_usd) rounded to 2 decimals; ordered by total spend DESC, supplier_name.",
 "SELECT supplier_name, ROUND(SUM(total_cost_usd), 2) AS total_spend_usd FROM fuel_uplifts GROUP BY supplier_name ORDER BY total_spend_usd DESC, supplier_name"),
("E126", ["AVG", "WHERE", "ROUND"], "One value: AVG(price_usd_per_litre) of 'Jet A-1' fuel uplifts, rounded to 4 decimals.",
 "SELECT ROUND(AVG(price_usd_per_litre), 4) AS avg_jet_a1_price FROM fuel_uplifts WHERE fuel_type = 'Jet A-1'"),
("E127", ["SUM"], "One value: SUM(co2_emissions_kg) across all fuel uplifts.",
 "SELECT SUM(co2_emissions_kg) AS total_co2_kg FROM fuel_uplifts"),
("E128", ["GROUP BY", "COUNT", "ORDER BY"], "Columns: commodity_category, number of shipments (any status); ordered by count DESC, commodity_category.",
 "SELECT commodity_category, COUNT(*) AS shipments FROM shipments GROUP BY commodity_category ORDER BY shipments DESC, commodity_category"),
("E129", ["GROUP BY", "COUNT"], "Columns: status, number of shipments; ordered by status.",
 "SELECT status, COUNT(*) AS shipments FROM shipments GROUP BY status ORDER BY status"),
("E130", ["SUM", "WHERE", "ROUND"], "One value: SUM(chargeable_weight_kg) of delivered shipments, rounded to 1 decimal.",
 "SELECT ROUND(SUM(chargeable_weight_kg), 1) AS total_chargeable_kg FROM shipments WHERE status = 'delivered'"),
("E131", ["COUNT", "IS NULL"], "One value: shipments whose customer_reference is NULL.",
 "SELECT COUNT(*) AS missing_customer_ref FROM shipments WHERE customer_reference IS NULL"),
("E132", ["ORDER BY", "LIMIT"], "Columns: awb_number, declared_value_usd of the 5 highest-value shipments; ordered by declared_value_usd DESC.",
 "SELECT awb_number, declared_value_usd FROM shipments ORDER BY declared_value_usd DESC LIMIT 5"),
("E133", ["GROUP BY", "COUNT"], "Columns: uld_type, number of flight_cargo legs; ordered by uld_type.",
 "SELECT uld_type, COUNT(*) AS legs FROM flight_cargo GROUP BY uld_type ORDER BY uld_type"),
("E134", ["COUNT", "IS NOT NULL"], "One value: flight_cargo legs with a non-NULL seal_number.",
 "SELECT COUNT(*) AS sealed_legs FROM flight_cargo WHERE seal_number IS NOT NULL"),
("E135", ["GROUP BY", "COUNT"], "Columns: leg_status, number of flight_cargo legs; ordered by leg_status.",
 "SELECT leg_status, COUNT(*) AS legs FROM flight_cargo GROUP BY leg_status ORDER BY leg_status"),
("E136", ["COUNT", "AND"], "One value: flight_cargo legs with deck 'main' and leg_status 'flown'.",
 "SELECT COUNT(*) AS main_deck_flown FROM flight_cargo WHERE deck = 'main' AND leg_status = 'flown'"),
("E137", ["GROUP BY", "COUNT"], "Columns: sent_via, number of invoices; ordered by sent_via.",
 "SELECT sent_via, COUNT(*) AS invoices FROM invoices GROUP BY sent_via ORDER BY sent_via"),
("E138", ["GROUP BY", "COUNT", "SUM"], "Columns: status, number of invoices, SUM(amount_usd) rounded to 2 decimals; ordered by status.",
 "SELECT status, COUNT(*) AS invoices, ROUND(SUM(amount_usd), 2) AS total_usd FROM invoices GROUP BY status ORDER BY status"),
("E139", ["SUM", "ROUND"], "One value: SUM(freight_charge_usd) over all invoices, rounded to 2 decimals.",
 "SELECT ROUND(SUM(freight_charge_usd), 2) AS total_freight_usd FROM invoices"),
("E140", ["COUNT", "WHERE"], "One value: invoices with status 'unpaid'.",
 "SELECT COUNT(*) AS unpaid_invoices FROM invoices WHERE status = 'unpaid'"),
("E141", ["GROUP BY", "COUNT", "SUM"], "Columns: original_currency, number of payments, SUM(amount_usd) rounded to 2 decimals; ordered by count DESC, original_currency.",
 "SELECT original_currency, COUNT(*) AS payments, ROUND(SUM(amount_usd), 2) AS total_usd FROM payments GROUP BY original_currency ORDER BY payments DESC, original_currency"),
("E142", ["SUM", "ROUND"], "One value: SUM(bank_charges_usd) over all payments, rounded to 2 decimals.",
 "SELECT ROUND(SUM(bank_charges_usd), 2) AS total_bank_charges_usd FROM payments"),
("E143", ["COUNT", "<>"], "One value: payments where original_currency is not 'USD'.",
 "SELECT COUNT(*) AS non_usd_payments FROM payments WHERE original_currency <> 'USD'"),
("E144", ["MAX"], "One value: the largest amount_usd of any payment.",
 "SELECT MAX(amount_usd) AS largest_payment_usd FROM payments"),
("E145", ["GROUP BY", "COUNT", "ORDER BY"], "Columns: incident_type, number of incidents; ordered by count DESC, incident_type.",
 "SELECT incident_type, COUNT(*) AS incidents FROM incidents GROUP BY incident_type ORDER BY incidents DESC, incident_type"),
("E146", ["GROUP BY", "COUNT"], "Columns: reported_by, number of incidents; ordered by reported_by.",
 "SELECT reported_by, COUNT(*) AS incidents FROM incidents GROUP BY reported_by ORDER BY reported_by"),
("E147", ["AVG", "WHERE", "ROUND"], "One value: AVG(delay_minutes) over incidents with incident_type 'delay', rounded to 1 decimal.",
 "SELECT ROUND(AVG(delay_minutes), 1) AS avg_incident_delay_min FROM incidents WHERE incident_type = 'delay'"),
("E148", ["COUNT", "AND"], "One value: incidents with severity 'high' and resolved = 0.",
 "SELECT COUNT(*) AS high_severity_open FROM incidents WHERE severity = 'high' AND resolved = 0"),
("E149", ["GROUP BY", "COUNT"], "Columns: status, number of insurance claims; ordered by status.",
 "SELECT status, COUNT(*) AS claims FROM insurance_claims GROUP BY status ORDER BY status"),
("E150", ["SUM", "WHERE", "ROUND"], "One value: SUM(approved_amount_usd) for insurance claims with status 'paid', rounded to 2 decimals.",
 "SELECT ROUND(SUM(approved_amount_usd), 2) AS total_paid_usd FROM insurance_claims WHERE status = 'paid'"),
("E151", ["GROUP BY", "COUNT"], "Columns: coverage_type, number of insurance claims; ordered by coverage_type.",
 "SELECT coverage_type, COUNT(*) AS claims FROM insurance_claims GROUP BY coverage_type ORDER BY coverage_type"),
("E152", ["GROUP BY", "WHERE", "COUNT"], "Columns: rejection_reason, number of rejected insurance claims; ordered by count DESC, rejection_reason.",
 "SELECT rejection_reason, COUNT(*) AS rejected_claims FROM insurance_claims WHERE status = 'rejected' GROUP BY rejection_reason ORDER BY rejected_claims DESC, rejection_reason"),
("E153", ["GROUP BY", "COUNT"], "Columns: declaration_type, number of customs declarations; ordered by declaration_type.",
 "SELECT declaration_type, COUNT(*) AS declarations FROM customs_declarations GROUP BY declaration_type ORDER BY declaration_type"),
("E154", ["SUM", "WHERE", "ROUND"], "Two values: SUM(duty_amount_usd) and SUM(vat_amount_usd) on import declarations, both rounded to 2 decimals.",
 "SELECT ROUND(SUM(duty_amount_usd), 2) AS total_duty_usd, ROUND(SUM(vat_amount_usd), 2) AS total_vat_usd FROM customs_declarations WHERE declaration_type = 'import'"),
("E155", ["COUNT", "WHERE"], "One value: customs declarations with inspection_result 'discrepancy'.",
 "SELECT COUNT(*) AS discrepancy_inspections FROM customs_declarations WHERE inspection_result = 'discrepancy'"),
("E156", ["GROUP BY", "COUNT", "ORDER BY"], "Columns: broker_name, number of customs declarations; ordered by count DESC, broker_name.",
 "SELECT broker_name, COUNT(*) AS declarations FROM customs_declarations GROUP BY broker_name ORDER BY declarations DESC, broker_name"),
("E157", ["GROUP BY", "COUNT", "ORDER BY"], "Columns: event_code, number of tracking events; ordered by count DESC, event_code.",
 "SELECT event_code, COUNT(*) AS events FROM tracking_events GROUP BY event_code ORDER BY events DESC, event_code"),
("E158", ["GROUP BY", "COUNT"], "Columns: recorded_by, number of tracking events; ordered by recorded_by.",
 "SELECT recorded_by, COUNT(*) AS events FROM tracking_events GROUP BY recorded_by ORDER BY recorded_by"),
("E159", ["COUNT", "<"], "One value: tracking events with temperature_c below 0.",
 "SELECT COUNT(*) AS subzero_readings FROM tracking_events WHERE temperature_c < 0"),
("E160", ["AVG", "WHERE", "ROUND"], "One value: AVG(weight_kg) on tracking events with event_code 'RCS', rounded to 1 decimal.",
 "SELECT ROUND(AVG(weight_kg), 1) AS avg_rcs_scale_weight_kg FROM tracking_events WHERE event_code = 'RCS'"),
]

MODERATE += [
("M41", ["JOIN", "foreign key"], "Columns: airline name, iata_code of its home hub airport; ordered by airline name.",
 """SELECT al.name AS airline_name, ap.iata_code AS home_hub
FROM airlines al JOIN airports ap ON ap.airport_id = al.home_hub_airport_id ORDER BY airline_name"""),
("M42", ["JOIN", "GROUP BY"], "Columns: manufacturer, number of aircraft (any status) built by it; ordered by manufacturer.",
 """SELECT t.manufacturer, COUNT(*) AS aircraft
FROM aircraft a JOIN aircraft_types t ON t.type_id = a.type_id GROUP BY t.manufacturer ORDER BY t.manufacturer"""),
("M43", ["GROUP BY", "HAVING"], "Columns: country, number of customers; only countries with at least 5 customers; ordered by count DESC, country.",
 """SELECT country, COUNT(*) AS customers FROM customers GROUP BY country HAVING COUNT(*) >= 5
ORDER BY customers DESC, country"""),
("M44", ["JOIN", "GROUP BY", "WHERE"], "Columns: iata_code, completed departures; airports in region 'europe' only; ordered by count DESC, iata_code.",
 """SELECT ap.iata_code, COUNT(*) AS completed_departures
FROM flights f JOIN airports ap ON ap.airport_id = f.origin_airport_id
WHERE ap.region = 'europe' AND f.status = 'completed'
GROUP BY ap.airport_id, ap.iata_code ORDER BY completed_departures DESC, ap.iata_code"""),
("M45", ["GROUP BY two columns"], "Columns: flight_type, status, number of flights; one row per combination that occurs; ordered by flight_type, status.",
 "SELECT flight_type, status, COUNT(*) AS flights FROM flights GROUP BY flight_type, status ORDER BY flight_type, status"),
("M46", ["anti-join", "NOT EXISTS"], "Column: tail_number of aircraft that have no flight at all (any status); ordered.",
 """SELECT a.tail_number FROM aircraft a
WHERE NOT EXISTS (SELECT 1 FROM flights f WHERE f.aircraft_id = a.aircraft_id) ORDER BY a.tail_number"""),
("M47", ["anti-join", "LEFT JOIN"], "Column: name of customers with no shipment at all; ordered by name.",
 """SELECT c.name FROM customers c LEFT JOIN shipments s ON s.customer_id = c.customer_id
WHERE s.shipment_id IS NULL ORDER BY c.name"""),
("M48", ["JOIN", "conditional aggregation"], "Columns: airline name, active crew members, active captains among them; ordered by airline name.",
 """SELECT al.name AS airline_name, COUNT(*) AS active_crew,
       SUM(CASE WHEN m.crew_rank = 'captain' THEN 1 ELSE 0 END) AS active_captains
FROM crew_members m JOIN airlines al ON al.airline_id = m.airline_id
WHERE m.is_active = 1 GROUP BY al.airline_id, al.name ORDER BY airline_name"""),
("M49", ["JOIN", "SUM", "LIMIT"], "Columns: iata_code, SUM(quantity_litres) of fuel uplifted there; the 5 airports with the most litres; ordered DESC.",
 """SELECT ap.iata_code, SUM(fu.quantity_litres) AS litres
FROM fuel_uplifts fu JOIN airports ap ON ap.airport_id = fu.airport_id
GROUP BY ap.airport_id, ap.iata_code ORDER BY litres DESC LIMIT 5"""),
("M50", ["multi-hop join", "AVG"], "Columns: airline name, AVG(saf_blend_pct) over the fuel uplifts of its flights, rounded to 2 decimals; ordered by average DESC.",
 """SELECT al.name AS airline_name, ROUND(AVG(fu.saf_blend_pct), 2) AS avg_saf_pct
FROM fuel_uplifts fu JOIN flights f ON f.flight_id = fu.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN airlines al ON al.airline_id = a.airline_id
GROUP BY al.airline_id, al.name ORDER BY avg_saf_pct DESC, airline_name"""),
("M51", ["GROUP BY", "WHERE"], "Columns: mro_provider, number of AOG maintenance records (is_aog = 1); providers without AOG omitted; ordered by count DESC, provider.",
 """SELECT mro_provider, COUNT(*) AS aog_records FROM maintenance_records WHERE is_aog = 1
GROUP BY mro_provider ORDER BY aog_records DESC, mro_provider"""),
("M52", ["JOIN", "SUM", "LIMIT"], "Columns: tail_number, total cost (parts + labour) of its completed maintenance, rounded to 2 decimals; the 5 most expensive aircraft.",
 """SELECT a.tail_number, ROUND(SUM(m.parts_cost_usd + m.labor_cost_usd), 2) AS maintenance_cost_usd
FROM maintenance_records m JOIN aircraft a ON a.aircraft_id = m.aircraft_id
WHERE m.status = 'completed' GROUP BY a.aircraft_id, a.tail_number ORDER BY maintenance_cost_usd DESC LIMIT 5"""),
("M53", ["JOIN", "GROUP BY", "HAVING"], "Columns: iata_code, number of maintenance records done at that airport; only airports with at least 30; ordered by count DESC, iata_code.",
 """SELECT ap.iata_code, COUNT(*) AS maintenance_records
FROM maintenance_records m JOIN airports ap ON ap.airport_id = m.airport_id
GROUP BY ap.airport_id, ap.iata_code HAVING COUNT(*) >= 30 ORDER BY maintenance_records DESC, ap.iata_code"""),
("M54", ["JOIN", "GROUP BY", "LIMIT"], "Columns: destination iata_code, number of delivered shipments to it; the top 5 destinations.",
 """SELECT ap.iata_code, COUNT(*) AS delivered_shipments
FROM shipments s JOIN airports ap ON ap.airport_id = s.destination_airport_id
WHERE s.status = 'delivered' GROUP BY ap.airport_id, ap.iata_code ORDER BY delivered_shipments DESC LIMIT 5"""),
("M55", ["JOIN", "GROUP BY", "SUM"], "Columns: customer_type, number of shipments (any status), SUM(declared_value_usd) rounded to 2 decimals; ordered by customer_type.",
 """SELECT c.customer_type, COUNT(*) AS shipments, ROUND(SUM(s.declared_value_usd), 2) AS declared_value_usd
FROM shipments s JOIN customers c ON c.customer_id = s.customer_id GROUP BY c.customer_type ORDER BY c.customer_type"""),
("M56", ["date grouping", "substr", "WHERE"], "Columns: booking month 'YYYY-MM', number of temperature-controlled shipments booked that month (any status); ordered by month.",
 """SELECT substr(booking_date, 1, 7) AS booking_month, COUNT(*) AS temp_controlled_shipments
FROM shipments WHERE is_temperature_controlled = 1 GROUP BY substr(booking_date, 1, 7) ORDER BY booking_month"""),
("M57", ["JOIN", "GROUP BY", "AVG"], "Columns: uld_type, number of shipment legs, AVG(total_weight_kg) of the shipments on those legs rounded to 1 decimal; ordered by uld_type.",
 """SELECT fc.uld_type, COUNT(*) AS legs, ROUND(AVG(s.total_weight_kg), 1) AS avg_shipment_kg
FROM flight_cargo fc JOIN shipments s ON s.shipment_id = fc.shipment_id GROUP BY fc.uld_type ORDER BY fc.uld_type"""),
("M58", ["multi-hop join", "date comparison", "GROUP BY"], "Columns: customer sales_region, number of overdue invoices (status not 'paid' and due_date before 2025-12-20); ordered by count DESC, region.",
 """SELECT c.sales_region, COUNT(*) AS overdue_invoices
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
WHERE i.status <> 'paid' AND i.due_date < '2025-12-20'
GROUP BY c.sales_region ORDER BY overdue_invoices DESC, c.sales_region"""),
("M59", ["JOIN", "GROUP BY", "AVG"], "Columns: service_level, AVG(amount_usd) of its invoices rounded to 2 decimals; ordered by service_level.",
 """SELECT s.service_level, ROUND(AVG(i.amount_usd), 2) AS avg_invoice_usd
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id GROUP BY s.service_level ORDER BY s.service_level"""),
("M60", ["GROUP BY", "<>", "SUM"], "Columns: original_currency, number of payments, SUM(amount_usd) rounded to 2 decimals; non-USD payments only; ordered by sum DESC.",
 """SELECT original_currency, COUNT(*) AS payments, ROUND(SUM(amount_usd), 2) AS amount_usd
FROM payments WHERE original_currency <> 'USD' GROUP BY original_currency ORDER BY amount_usd DESC"""),
("M61", ["JOIN", "SUM", "LIMIT"], "Columns: customer name, SUM(bank_charges_usd) of its payments rounded to 2 decimals; the 5 customers with the highest bank charges.",
 """SELECT c.name, ROUND(SUM(p.bank_charges_usd), 2) AS bank_charges_usd
FROM payments p JOIN customers c ON c.customer_id = p.customer_id
GROUP BY c.customer_id, c.name ORDER BY bank_charges_usd DESC LIMIT 5"""),
("M62", ["GROUP BY", "conditional aggregation"], "Columns: root_cause, number of incidents, number of resolved incidents; ordered by root_cause.",
 """SELECT root_cause, COUNT(*) AS incidents, SUM(CASE WHEN resolved = 1 THEN 1 ELSE 0 END) AS resolved_incidents
FROM incidents GROUP BY root_cause ORDER BY root_cause"""),
("M63", ["multi-hop join", "GROUP BY"], "Columns: airline name (airline operating the flight of the incident's shipment leg), number of incidents; ordered by count DESC, name.",
 """SELECT al.name AS airline_name, COUNT(*) AS incidents
FROM incidents i JOIN flight_cargo fc ON fc.flight_cargo_id = i.flight_cargo_id JOIN flights f ON f.flight_id = fc.flight_id
JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
GROUP BY al.airline_id, al.name ORDER BY incidents DESC, airline_name"""),
("M64", ["JOIN", "GROUP BY", "HAVING"], "Columns: customer name, number of insurance claims, SUM(claimed_amount_usd) rounded to 2 decimals; customers with at least 3 claims; ordered by claims DESC, name.",
 """SELECT c.name, COUNT(*) AS claims, ROUND(SUM(ic.claimed_amount_usd), 2) AS claimed_usd
FROM insurance_claims ic JOIN customers c ON c.customer_id = ic.customer_id
GROUP BY c.customer_id, c.name HAVING COUNT(*) >= 3 ORDER BY claims DESC, c.name"""),
("M65", ["GROUP BY", "WHERE"], "Columns: customs_country, number of declarations with status 'held'; ordered by count DESC, country.",
 """SELECT customs_country, COUNT(*) AS held_declarations FROM customs_declarations WHERE status = 'held'
GROUP BY customs_country ORDER BY held_declarations DESC, customs_country"""),
("M66", ["GROUP BY", "SUM", "LIMIT"], "Columns: goods_description, SUM(customs_value_usd) of import declarations rounded to 2 decimals; the top 5 goods.",
 """SELECT goods_description, ROUND(SUM(customs_value_usd), 2) AS import_value_usd
FROM customs_declarations WHERE declaration_type = 'import'
GROUP BY goods_description ORDER BY import_value_usd DESC LIMIT 5"""),
("M67", ["JOIN", "GROUP BY", "LIMIT"], "Columns: warehouse_code, number of customs declarations lodged at it; the 5 warehouses with most declarations.",
 """SELECT w.warehouse_code, COUNT(*) AS declarations
FROM customs_declarations cd JOIN warehouses w ON w.warehouse_id = cd.warehouse_id
GROUP BY w.warehouse_id, w.warehouse_code ORDER BY declarations DESC LIMIT 5"""),
("M68", ["JOIN", "GROUP BY", "LIMIT"], "Columns: iata_code, number of NFD (notified for delivery) tracking events at that airport; the 5 airports with most.",
 """SELECT ap.iata_code, COUNT(*) AS nfd_events
FROM tracking_events te JOIN airports ap ON ap.airport_id = te.airport_id
WHERE te.event_code = 'NFD' GROUP BY ap.airport_id, ap.iata_code ORDER BY nfd_events DESC LIMIT 5"""),
("M69", ["anti-join", "NOT EXISTS", "GROUP BY"], "Columns: destination iata_code, number of shipments with status 'delivered' that have no DLV tracking event (not yet handed over); airports with none omitted; ordered by count DESC, iata_code.",
 """SELECT ap.iata_code, COUNT(*) AS delivered_not_handed_over
FROM shipments s JOIN airports ap ON ap.airport_id = s.destination_airport_id
WHERE s.status = 'delivered'
  AND NOT EXISTS (SELECT 1 FROM tracking_events te WHERE te.shipment_id = s.shipment_id AND te.event_code = 'DLV')
GROUP BY ap.airport_id, ap.iata_code ORDER BY delivered_not_handed_over DESC, ap.iata_code"""),
("M70", ["JOIN", "GROUP BY", "LIMIT"], "Columns: employee_number, number of completed assignments as pilot flying (is_pilot_flying = 1); the 3 crew members with most (ties at the top by employee_number).",
 """SELECT m.employee_number, COUNT(*) AS sectors_flown
FROM crew_assignments ca JOIN crew_members m ON m.crew_member_id = ca.crew_member_id
WHERE ca.is_pilot_flying = 1 AND ca.assignment_status = 'completed'
GROUP BY m.crew_member_id, m.employee_number ORDER BY sectors_flown DESC, m.employee_number LIMIT 3"""),
("M71", ["JOIN", "GROUP BY", "AVG"], "Columns: base airport iata_code, number of active captains based there, AVG(total_flight_hours) of them rounded to 0 decimals; ordered by iata_code.",
 """SELECT ap.iata_code, COUNT(*) AS active_captains, ROUND(AVG(m.total_flight_hours), 0) AS avg_flight_hours
FROM crew_members m JOIN airports ap ON ap.airport_id = m.base_airport_id
WHERE m.crew_rank = 'captain' AND m.is_active = 1 GROUP BY ap.airport_id, ap.iata_code ORDER BY ap.iata_code"""),
("M72", ["multi-hop join", "SUM"], "Columns: airline name (the crew member's airline), SUM(per_diem_usd) of completed assignments rounded to 2 decimals; ordered by sum DESC.",
 """SELECT al.name AS airline_name, ROUND(SUM(ca.per_diem_usd), 2) AS per_diem_usd
FROM crew_assignments ca JOIN crew_members m ON m.crew_member_id = ca.crew_member_id JOIN airlines al ON al.airline_id = m.airline_id
WHERE ca.assignment_status = 'completed' GROUP BY al.airline_id, al.name ORDER BY per_diem_usd DESC"""),
("M73", ["GROUP BY", "date arithmetic", "IS NOT NULL"], "Columns: weather_at_departure, number of completed flights, average departure delay in minutes (actual - scheduled departure) rounded to 1 decimal; flights without weather omitted; ordered by delay DESC.",
 """SELECT weather_at_departure, COUNT(*) AS completed_flights,
       ROUND(AVG((julianday(actual_departure) - julianday(scheduled_departure)) * 1440), 1) AS avg_departure_delay_min
FROM flights WHERE status = 'completed' AND weather_at_departure IS NOT NULL
GROUP BY weather_at_departure ORDER BY avg_departure_delay_min DESC"""),
("M74", ["date grouping", "substr", "WHERE"], "Columns: month 'YYYY-MM' of scheduled_departure, number of cancelled flights; months without cancellations omitted; ordered by month.",
 """SELECT substr(scheduled_departure, 1, 7) AS month, COUNT(*) AS cancelled_flights
FROM flights WHERE status = 'cancelled' GROUP BY substr(scheduled_departure, 1, 7) ORDER BY month"""),
("M75", ["LEFT JOIN", "conditional aggregation"], "Columns: airline name, owned aircraft, leased aircraft (any status, 0 if none); ordered by airline name.",
 """SELECT al.name AS airline_name,
       SUM(CASE WHEN a.ownership = 'owned' THEN 1 ELSE 0 END) AS owned_aircraft,
       SUM(CASE WHEN a.ownership = 'leased' THEN 1 ELSE 0 END) AS leased_aircraft
FROM airlines al LEFT JOIN aircraft a ON a.airline_id = al.airline_id
GROUP BY al.airline_id, al.name ORDER BY airline_name"""),
("M76", ["JOIN", "GROUP BY", "WHERE"], "Columns: iata_code, number of warehouses, SUM(floor_area_m2); airports in region 'asia_pacific'; ordered by area DESC.",
 """SELECT ap.iata_code, COUNT(*) AS warehouses, SUM(w.floor_area_m2) AS floor_area_m2
FROM warehouses w JOIN airports ap ON ap.airport_id = w.airport_id
WHERE ap.region = 'asia_pacific' GROUP BY ap.airport_id, ap.iata_code ORDER BY floor_area_m2 DESC"""),
("M77", ["JOIN", "date arithmetic", "AVG"], "Columns: origin iata_code, average days between booking_date and requested_delivery_date of express shipments (any status) rounded to 2; ordered by iata_code.",
 """SELECT ap.iata_code, ROUND(AVG(julianday(s.requested_delivery_date) - julianday(s.booking_date)), 2) AS avg_requested_days
FROM shipments s JOIN airports ap ON ap.airport_id = s.origin_airport_id
WHERE s.service_level = 'express' GROUP BY ap.airport_id, ap.iata_code ORDER BY ap.iata_code"""),
("M78", ["GROUP BY", "AVG"], "Columns: payment_terms_days, number of invoices, AVG(amount_usd) rounded to 2 decimals; ordered by payment_terms_days.",
 """SELECT payment_terms_days, COUNT(*) AS invoices, ROUND(AVG(amount_usd), 2) AS avg_amount_usd
FROM invoices GROUP BY payment_terms_days ORDER BY payment_terms_days"""),
("M79", ["JOIN", "GROUP BY", "HAVING"], "Columns: customer name, number of dangerous-goods shipments (any status); customers with at least 8; ordered by count DESC, name.",
 """SELECT c.name, COUNT(*) AS dg_shipments
FROM shipments s JOIN customers c ON c.customer_id = s.customer_id
WHERE s.is_dangerous_goods = 1 GROUP BY c.customer_id, c.name HAVING COUNT(*) >= 8 ORDER BY dg_shipments DESC, c.name"""),
("M80", ["multi-hop join", "AVG"], "Columns: aircraft model, AVG(fuel_burned_kg) per fuel uplift (one per flight) rounded to 0 decimals; ordered by average DESC.",
 """SELECT t.model, ROUND(AVG(fu.fuel_burned_kg), 0) AS avg_fuel_burned_kg
FROM fuel_uplifts fu JOIN flights f ON f.flight_id = fu.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN aircraft_types t ON t.type_id = a.type_id GROUP BY t.type_id, t.model ORDER BY avg_fuel_burned_kg DESC"""),
("M81", ["LEFT JOIN", "GROUP BY"], "Columns: iata_code, number of warehouses at that airport (including 0); ordered by count DESC, iata_code.",
 """SELECT ap.iata_code, COUNT(w.warehouse_id) AS warehouses
FROM airports ap LEFT JOIN warehouses w ON w.airport_id = ap.airport_id
GROUP BY ap.airport_id, ap.iata_code ORDER BY warehouses DESC, ap.iata_code"""),
("M82", ["JOIN", "GROUP BY", "SUM"], "Columns: airport country, SUM(monthly_rent_usd) across its warehouses rounded to 2 decimals; ordered by total DESC, country.",
 """SELECT ap.country, ROUND(SUM(w.monthly_rent_usd), 2) AS total_monthly_rent_usd
FROM warehouses w JOIN airports ap ON ap.airport_id = w.airport_id
GROUP BY ap.country ORDER BY total_monthly_rent_usd DESC, ap.country"""),
("M83", ["JOIN", "WHERE", "HAVING"], "Columns: iata_code, number of 24-hour customs-bonded warehouses (is_bonded = 1 AND operates_24h = 1); only airports with at least 2; ordered by count DESC, iata_code.",
 """SELECT ap.iata_code, COUNT(*) AS bonded_24h_warehouses
FROM warehouses w JOIN airports ap ON ap.airport_id = w.airport_id
WHERE w.is_bonded = 1 AND w.operates_24h = 1
GROUP BY ap.airport_id, ap.iata_code HAVING COUNT(*) >= 2 ORDER BY bonded_24h_warehouses DESC, ap.iata_code"""),
("M84", ["GROUP BY", "AVG", "ROUND"], "Columns: operator_name, AVG(floor_area_m2) of warehouses operated rounded to 0 decimals; ordered by average DESC, operator_name.",
 """SELECT operator_name, ROUND(AVG(floor_area_m2), 0) AS avg_floor_area_m2
FROM warehouses GROUP BY operator_name ORDER BY avg_floor_area_m2 DESC, operator_name"""),
("M85", ["NOT EXISTS", "anti-join"], "Column: iata_code of airports with no warehouse having a dangerous-goods area (has_dg_area = 1); ordered by iata_code.",
 """SELECT ap.iata_code FROM airports ap
WHERE NOT EXISTS (SELECT 1 FROM warehouses w WHERE w.airport_id = ap.airport_id AND w.has_dg_area = 1)
ORDER BY ap.iata_code"""),
("M86", ["JOIN", "WHERE", "IN"], "Columns: warehouse operator_name, number of NFD or DLV tracking events at bonded warehouses (is_bonded = 1); ordered by count DESC, operator_name.",
 """SELECT w.operator_name, COUNT(*) AS handover_scans
FROM tracking_events te JOIN warehouses w ON w.warehouse_id = te.warehouse_id
WHERE w.is_bonded = 1 AND te.event_code IN ('NFD', 'DLV')
GROUP BY w.operator_name ORDER BY handover_scans DESC, w.operator_name"""),
("M87", ["JOIN x2", "country match", "GROUP BY"], "Columns: country, number of completed domestic flights (origin and destination airports in the same country); ordered by count DESC, country.",
 """SELECT o.country, COUNT(*) AS domestic_completed_flights
FROM flights f
JOIN airports o ON o.airport_id = f.origin_airport_id
JOIN airports d ON d.airport_id = f.destination_airport_id
WHERE f.status = 'completed' AND o.country = d.country
GROUP BY o.country ORDER BY domestic_completed_flights DESC, o.country"""),
("M88", ["JOIN x2", "SUM", "unit conversion"], "Columns: origin airport region, number of inter-regional non-cancelled shipments (origin region <> destination region), total actual weight in tonnes rounded to 1 decimal; ordered by shipments DESC, region.",
 """SELECT o.region AS origin_region, COUNT(*) AS shipments, ROUND(SUM(s.total_weight_kg) / 1000.0, 1) AS total_tonnes
FROM shipments s
JOIN airports o ON o.airport_id = s.origin_airport_id
JOIN airports d ON d.airport_id = s.destination_airport_id
WHERE s.status <> 'cancelled' AND o.region <> d.region
GROUP BY o.region ORDER BY shipments DESC, origin_region"""),
("M89", ["JOIN", "GROUP BY", "SUM"], "Columns: aircraft model, SUM(total_flight_hours) across all aircraft of that model; ordered by total hours DESC.",
 """SELECT t.model, SUM(a.total_flight_hours) AS fleet_flight_hours
FROM aircraft a JOIN aircraft_types t ON t.type_id = a.type_id
GROUP BY t.type_id, t.model ORDER BY fleet_flight_hours DESC, t.model"""),
("M90", ["JOIN", "GROUP BY"], "Columns: home airport iata_code, number of aircraft based there (any status); ordered by count DESC, iata_code.",
 """SELECT ap.iata_code, COUNT(*) AS based_aircraft
FROM aircraft a JOIN airports ap ON ap.airport_id = a.home_airport_id
GROUP BY ap.airport_id, ap.iata_code ORDER BY based_aircraft DESC, ap.iata_code"""),
("M91", ["WHERE", "GROUP BY", "AVG"], "Columns: lessor_name, number of leased aircraft, AVG(total_cycles) rounded to 0 decimals; ordered by count DESC, lessor_name.",
 """SELECT lessor_name, COUNT(*) AS leased_aircraft, ROUND(AVG(total_cycles), 0) AS avg_cycles
FROM aircraft WHERE ownership = 'leased' GROUP BY lessor_name ORDER BY leased_aircraft DESC, lessor_name"""),
("M92", ["multi-hop join", "conditional aggregation", "percentages"], "Columns: airline name, completed flights, charter share in percent (charter / completed * 100) rounded to 1 decimal; ordered by airline name.",
 """SELECT al.name AS airline_name, COUNT(*) AS completed_flights,
       ROUND(100.0 * SUM(CASE WHEN f.flight_type = 'charter' THEN 1 ELSE 0 END) / COUNT(*), 1) AS charter_pct
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
WHERE f.status = 'completed' GROUP BY al.airline_id, al.name ORDER BY airline_name"""),
("M93", ["multi-hop join", "AVG", "ROUND"], "Columns: aircraft model, completed flights, AVG(distance_km) rounded to 0 decimals; ordered by flights DESC, model.",
 """SELECT t.model, COUNT(*) AS completed_flights, ROUND(AVG(f.distance_km), 0) AS avg_distance_km
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN aircraft_types t ON t.type_id = a.type_id
WHERE f.status = 'completed' GROUP BY t.type_id, t.model ORDER BY completed_flights DESC, t.model"""),
("M94", ["JOIN", "GROUP BY", "LIMIT"], "Columns: destination iata_code, number of completed arrivals; top 5 destinations by arrivals.",
 """SELECT ap.iata_code, COUNT(*) AS completed_arrivals
FROM flights f JOIN airports ap ON ap.airport_id = f.destination_airport_id
WHERE f.status = 'completed' GROUP BY ap.airport_id, ap.iata_code ORDER BY completed_arrivals DESC LIMIT 5"""),
("M95", ["JOIN", "SUM", "LIMIT"], "Columns: tail_number, total distance_km flown on completed flights; top 5 aircraft.",
 """SELECT a.tail_number, SUM(f.distance_km) AS total_distance_km
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id
WHERE f.status = 'completed' GROUP BY a.aircraft_id, a.tail_number ORDER BY total_distance_km DESC LIMIT 5"""),
("M96", ["multi-hop join", "date arithmetic", "AVG"], "Columns: airline name, average departure delay in minutes (actual - scheduled departure, completed flights) rounded to 1 decimal; ordered by delay DESC, airline name.",
 """SELECT al.name AS airline_name,
       ROUND(AVG((julianday(f.actual_departure) - julianday(f.scheduled_departure)) * 1440), 1) AS avg_departure_delay_min
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
WHERE f.status = 'completed' GROUP BY al.airline_id, al.name ORDER BY avg_departure_delay_min DESC, airline_name"""),
("M97", ["multi-hop join", "GROUP BY", "WHERE"], "Columns: aircraft model, number of cancelled flights; ordered by count DESC, model.",
 """SELECT t.model, COUNT(*) AS cancelled_flights
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN aircraft_types t ON t.type_id = a.type_id
WHERE f.status = 'cancelled' GROUP BY t.type_id, t.model ORDER BY cancelled_flights DESC, t.model"""),
("M98", ["JOIN", "date arithmetic", "percentages"], "Columns: origin airport region, completed flights, share departing more than 15 minutes late in percent rounded to 1 decimal; ordered by late share DESC, region.",
 """SELECT ap.region, COUNT(*) AS completed_flights,
       ROUND(100.0 * SUM(CASE WHEN (julianday(f.actual_departure) - julianday(f.scheduled_departure)) * 1440 > 15 THEN 1 ELSE 0 END) / COUNT(*), 1) AS late_dep_pct
FROM flights f JOIN airports ap ON ap.airport_id = f.origin_airport_id
WHERE f.status = 'completed' GROUP BY ap.region ORDER BY late_dep_pct DESC, ap.region"""),
("M99", ["LEFT JOIN", "multi-hop join", "GROUP BY"], "Columns: airline name, number of flights with status 'scheduled' (0 if none); ordered by count DESC, airline name.",
 """SELECT al.name AS airline_name, COUNT(f.flight_id) AS scheduled_flights
FROM airlines al
LEFT JOIN aircraft a ON a.airline_id = al.airline_id
LEFT JOIN flights f ON f.aircraft_id = a.aircraft_id AND f.status = 'scheduled'
GROUP BY al.airline_id, al.name ORDER BY scheduled_flights DESC, airline_name"""),
("M100", ["JOIN x2", "HAVING", "date arithmetic"], "Columns: origin IATA, destination IATA, completed flights, average arrival delay in minutes rounded to 1 decimal; only routes with at least 30 completed flights; ordered by delay DESC, origin, destination.",
 """SELECT o.iata_code AS origin, d.iata_code AS destination, COUNT(*) AS completed_flights,
       ROUND(AVG((julianday(f.actual_arrival) - julianday(f.scheduled_arrival)) * 1440), 1) AS avg_arrival_delay_min
FROM flights f
JOIN airports o ON o.airport_id = f.origin_airport_id
JOIN airports d ON d.airport_id = f.destination_airport_id
WHERE f.status = 'completed'
GROUP BY o.iata_code, d.iata_code HAVING COUNT(*) >= 30 ORDER BY avg_arrival_delay_min DESC, origin, destination"""),
("M101", ["NOT EXISTS", "anti-join"], "Column: aircraft model of aircraft types that have no aircraft with status 'retired'; ordered by model.",
 """SELECT t.model FROM aircraft_types t
WHERE NOT EXISTS (SELECT 1 FROM aircraft a WHERE a.type_id = t.type_id AND a.status = 'retired')
ORDER BY t.model"""),
("M102", ["JOIN", "date filtering", "GROUP BY"], "Columns: tail_number, completed flights in Q4 2025 (actual_departure from 2025-10-01 to before 2026-01-01); ordered by count DESC, tail_number.",
 """SELECT a.tail_number, COUNT(*) AS q4_flights
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id
WHERE f.status = 'completed' AND f.actual_departure >= '2025-10-01' AND f.actual_departure < '2026-01-01'
GROUP BY a.aircraft_id, a.tail_number ORDER BY q4_flights DESC, a.tail_number"""),
("M103", ["JOIN", "SUM", "LIMIT"], "Columns: airport iata_code, total CO2 emissions in tonnes (SUM(co2_emissions_kg) / 1000.0) from fuel uplifts there rounded to 1 decimal; top 5 airports.",
 """SELECT ap.iata_code, ROUND(SUM(fu.co2_emissions_kg) / 1000.0, 1) AS co2_tonnes
FROM fuel_uplifts fu JOIN airports ap ON ap.airport_id = fu.airport_id
GROUP BY ap.airport_id, ap.iata_code ORDER BY co2_tonnes DESC LIMIT 5"""),
("M104", ["multi-hop join", "SUM", "ROUND"], "Columns: airline name, total fuel spend (SUM(total_cost_usd)) across uplifts of its flights rounded to 2 decimals; ordered by spend DESC, airline name.",
 """SELECT al.name AS airline_name, ROUND(SUM(fu.total_cost_usd), 2) AS fuel_spend_usd
FROM fuel_uplifts fu JOIN flights f ON f.flight_id = fu.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN airlines al ON al.airline_id = a.airline_id
GROUP BY al.airline_id, al.name ORDER BY fuel_spend_usd DESC, airline_name"""),
("M105", ["multi-hop join", "AVG", "ROUND"], "Columns: aircraft model, AVG(saf_blend_pct) across its fuel uplifts rounded to 2 decimals; ordered by average DESC, model.",
 """SELECT t.model, ROUND(AVG(fu.saf_blend_pct), 2) AS avg_saf_pct
FROM fuel_uplifts fu JOIN flights f ON f.flight_id = fu.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN aircraft_types t ON t.type_id = a.type_id
GROUP BY t.type_id, t.model ORDER BY avg_saf_pct DESC, t.model"""),
("M106", ["JOIN", "conditional aggregation", "percentages"], "Columns: airport region, fuel uplifts, hydrant delivery share in percent (hydrant / all * 100) rounded to 1 decimal; ordered by share DESC, region.",
 """SELECT ap.region, COUNT(*) AS uplifts,
       ROUND(100.0 * SUM(CASE WHEN fu.delivery_method = 'hydrant' THEN 1 ELSE 0 END) / COUNT(*), 1) AS hydrant_pct
FROM fuel_uplifts fu JOIN airports ap ON ap.airport_id = fu.airport_id
GROUP BY ap.region ORDER BY hydrant_pct DESC, ap.region"""),
("M107", ["date grouping", "substr", "SUM"], "Columns: month 'YYYY-MM' of uplift_time, total litres, SUM(total_cost_usd) rounded to 2 decimals; ordered by month.",
 """SELECT substr(uplift_time, 1, 7) AS month, SUM(quantity_litres) AS total_litres, ROUND(SUM(total_cost_usd), 2) AS total_cost_usd
FROM fuel_uplifts GROUP BY substr(uplift_time, 1, 7) ORDER BY month"""),
("M108", ["JOIN", "WHERE", "AVG"], "Columns: airport country, AVG(price_usd_per_litre) for 'Jet A-1' uplifts rounded to 4 decimals; ordered by average DESC, country.",
 """SELECT ap.country, ROUND(AVG(fu.price_usd_per_litre), 4) AS avg_jet_a1_price
FROM fuel_uplifts fu JOIN airports ap ON ap.airport_id = fu.airport_id
WHERE fu.fuel_type = 'Jet A-1' GROUP BY ap.country ORDER BY avg_jet_a1_price DESC, ap.country"""),
("M109", ["multi-hop join", "arithmetic expression", "AVG"], "Columns: aircraft model, average fuel burned per 1,000 km (1000.0 * fuel_burned_kg / distance_km) rounded to 1 decimal; ordered by rate DESC, model.",
 """SELECT t.model, ROUND(AVG(1000.0 * fu.fuel_burned_kg / f.distance_km), 1) AS kg_per_1000km
FROM fuel_uplifts fu JOIN flights f ON f.flight_id = fu.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN aircraft_types t ON t.type_id = a.type_id
GROUP BY t.type_id, t.model ORDER BY kg_per_1000km DESC, t.model"""),
("M110", ["JOIN", "WHERE", "HAVING"], "Columns: airport iata_code, number of SAF uplifts (saf_blend_pct > 0); only airports with at least 50; ordered by count DESC, iata_code.",
 """SELECT ap.iata_code, COUNT(*) AS saf_uplifts
FROM fuel_uplifts fu JOIN airports ap ON ap.airport_id = fu.airport_id
WHERE fu.saf_blend_pct > 0
GROUP BY ap.airport_id, ap.iata_code HAVING COUNT(*) >= 50 ORDER BY saf_uplifts DESC, ap.iata_code"""),
("M111", ["LEFT JOIN", "GROUP BY"], "Columns: airline name, number of inactive crew members (is_active = 0; 0 if none); ordered by count DESC, airline name.",
 """SELECT al.name AS airline_name, COUNT(m.crew_member_id) AS inactive_crew
FROM airlines al LEFT JOIN crew_members m ON m.airline_id = al.airline_id AND m.is_active = 0
GROUP BY al.airline_id, al.name ORDER BY inactive_crew DESC, airline_name"""),
("M112", ["JOIN", "WHERE", "AVG"], "Columns: aircraft model, number of active pilots type-rated on it, AVG(total_flight_hours) rounded to 0 decimals; ordered by average DESC, model.",
 """SELECT t.model, COUNT(*) AS active_pilots, ROUND(AVG(m.total_flight_hours), 0) AS avg_flight_hours
FROM crew_members m JOIN aircraft_types t ON t.type_id = m.type_rating_id
WHERE m.is_active = 1 GROUP BY t.type_id, t.model ORDER BY avg_flight_hours DESC, t.model"""),
("M113", ["WHERE", "GROUP BY", "SUM"], "Columns: duty_role, completed assignments, total credited block hours (SUM(block_minutes_credited) / 60.0) rounded to 1 decimal; ordered by hours DESC, duty_role.",
 """SELECT duty_role, COUNT(*) AS completed_assignments, ROUND(SUM(block_minutes_credited) / 60.0, 1) AS block_hours
FROM crew_assignments WHERE assignment_status = 'completed'
GROUP BY duty_role ORDER BY block_hours DESC, duty_role"""),
("M114", ["multi-hop join", "SUM", "LIMIT"], "Columns: crew base airport iata_code, SUM(per_diem_usd) for completed assignments rounded to 2 decimals; top 5 base airports.",
 """SELECT ap.iata_code, ROUND(SUM(ca.per_diem_usd), 2) AS total_per_diem_usd
FROM crew_assignments ca JOIN crew_members m ON m.crew_member_id = ca.crew_member_id
JOIN airports ap ON ap.airport_id = m.base_airport_id
WHERE ca.assignment_status = 'completed'
GROUP BY ap.airport_id, ap.iata_code ORDER BY total_per_diem_usd DESC LIMIT 5"""),
("M115", ["multi-hop join", "WHERE", "LIMIT"], "Columns: destination airport iata_code, number of crew assignments requiring a hotel (hotel_required = 1) arriving there; top 5 airports.",
 """SELECT ap.iata_code, COUNT(*) AS hotel_assignments
FROM crew_assignments ca JOIN flights f ON f.flight_id = ca.flight_id
JOIN airports ap ON ap.airport_id = f.destination_airport_id
WHERE ca.hotel_required = 1 GROUP BY ap.airport_id, ap.iata_code ORDER BY hotel_assignments DESC LIMIT 5"""),
("M116", ["multi-hop join", "IS NOT NULL", "AVG"], "Columns: airline name, average pre-duty rest in hours (rest_minutes_before / 60.0) where recorded, rounded to 2 decimals; ordered by hours DESC, airline name.",
 """SELECT al.name AS airline_name, ROUND(AVG(ca.rest_minutes_before / 60.0), 2) AS avg_rest_hours
FROM crew_assignments ca JOIN crew_members m ON m.crew_member_id = ca.crew_member_id
JOIN airlines al ON al.airline_id = m.airline_id
WHERE ca.rest_minutes_before IS NOT NULL GROUP BY al.airline_id, al.name ORDER BY avg_rest_hours DESC, airline_name"""),
("M117", ["NOT EXISTS", "anti-join"], "Columns: employee_number, first_name, last_name of crew members who have never had a crew assignment requiring a hotel (hotel_required = 1); ordered by employee_number.",
 """SELECT m.employee_number, m.first_name, m.last_name
FROM crew_members m
WHERE NOT EXISTS (SELECT 1 FROM crew_assignments ca WHERE ca.crew_member_id = m.crew_member_id AND ca.hotel_required = 1)
ORDER BY m.employee_number"""),
("M118", ["JOIN", "date arithmetic", "AVG"], "Columns: maintenance airport region, number of completed maintenance events, average duration in hours ((end_time - start_time) * 24) rounded to 1 decimal; ordered by hours DESC, region.",
 """SELECT ap.region, COUNT(*) AS completed_records,
       ROUND(AVG((julianday(m.end_time) - julianday(m.start_time)) * 24), 1) AS avg_duration_hours
FROM maintenance_records m JOIN airports ap ON ap.airport_id = m.airport_id
WHERE m.status = 'completed' GROUP BY ap.region ORDER BY avg_duration_hours DESC, ap.region"""),
("M119", ["multi-hop join", "SUM", "conditional aggregation"], "Columns: airline name, completed maintenance total cost (parts + labor) rounded to 2 decimals, AOG events among completed maintenance; ordered by cost DESC, airline name.",
 """SELECT al.name AS airline_name,
       ROUND(SUM(m.parts_cost_usd + m.labor_cost_usd), 2) AS total_cost_usd,
       SUM(CASE WHEN m.is_aog = 1 THEN 1 ELSE 0 END) AS aog_events
FROM maintenance_records m JOIN aircraft a ON a.aircraft_id = m.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
WHERE m.status = 'completed' GROUP BY al.airline_id, al.name ORDER BY total_cost_usd DESC, airline_name"""),
("M120", ["multi-hop join", "SUM", "ROUND"], "Columns: aircraft model, SUM(labor_hours) of completed maintenance rounded to 1 decimal; ordered by hours DESC, model.",
 """SELECT t.model, ROUND(SUM(m.labor_hours), 1) AS total_labor_hours
FROM maintenance_records m JOIN aircraft a ON a.aircraft_id = m.aircraft_id JOIN aircraft_types t ON t.type_id = a.type_id
WHERE m.status = 'completed' GROUP BY t.type_id, t.model ORDER BY total_labor_hours DESC, t.model"""),
("M121", ["multi-hop join", "SUM"], "Columns: airline name, total deferred_items_count across all maintenance records on its fleet; ordered by count DESC, airline name.",
 """SELECT al.name AS airline_name, SUM(m.deferred_items_count) AS total_deferred_items
FROM maintenance_records m JOIN aircraft a ON a.aircraft_id = m.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
GROUP BY al.airline_id, al.name ORDER BY total_deferred_items DESC, airline_name"""),
("M122", ["JOIN", "WHERE", "GROUP BY"], "Columns: airport iata_code, number of AOG maintenance events (is_aog = 1) there; airports with none omitted; ordered by count DESC, iata_code.",
 """SELECT ap.iata_code, COUNT(*) AS aog_events
FROM maintenance_records m JOIN airports ap ON ap.airport_id = m.airport_id
WHERE m.is_aog = 1 GROUP BY ap.airport_id, ap.iata_code ORDER BY aog_events DESC, ap.iata_code"""),
("M123", ["LEFT JOIN", "COUNT DISTINCT", "GROUP BY"], "Columns: customer_type, number of customers in that segment, number of non-cancelled shipments from them; ordered by shipments DESC, customer_type.",
 """SELECT c.customer_type, COUNT(DISTINCT c.customer_id) AS customers, COUNT(s.shipment_id) AS non_cancelled_shipments
FROM customers c LEFT JOIN shipments s ON s.customer_id = c.customer_id AND s.status <> 'cancelled'
GROUP BY c.customer_type ORDER BY non_cancelled_shipments DESC, c.customer_type"""),
("M124", ["JOIN", "conditional aggregation", "percentages"], "Columns: loyalty_tier, total shipments, express share in percent (express / all * 100) rounded to 1 decimal; ordered by share DESC, loyalty_tier.",
 """SELECT c.loyalty_tier, COUNT(*) AS shipments,
       ROUND(100.0 * SUM(CASE WHEN s.service_level = 'express' THEN 1 ELSE 0 END) / COUNT(*), 1) AS express_pct
FROM shipments s JOIN customers c ON c.customer_id = s.customer_id
GROUP BY c.loyalty_tier ORDER BY express_pct DESC, c.loyalty_tier"""),
("M125", ["JOIN", "WHERE", "AVG"], "Columns: customer_type, AVG(declared_value_usd) over non-cancelled shipments rounded to 2 decimals; ordered by average DESC, customer_type.",
 """SELECT c.customer_type, ROUND(AVG(s.declared_value_usd), 2) AS avg_declared_value_usd
FROM shipments s JOIN customers c ON c.customer_id = s.customer_id
WHERE s.status <> 'cancelled' GROUP BY c.customer_type ORDER BY avg_declared_value_usd DESC, c.customer_type"""),
("M126", ["JOIN x2", "SUM", "LIMIT"], "Columns: origin IATA, destination IATA, delivered chargeable weight in tonnes (SUM(chargeable_weight_kg) / 1000.0) rounded to 1 decimal; top 5 lanes.",
 """SELECT o.iata_code AS origin, d.iata_code AS destination, ROUND(SUM(s.chargeable_weight_kg) / 1000.0, 1) AS chargeable_tonnes
FROM shipments s
JOIN airports o ON o.airport_id = s.origin_airport_id
JOIN airports d ON d.airport_id = s.destination_airport_id
WHERE s.status = 'delivered' GROUP BY o.iata_code, d.iata_code ORDER BY chargeable_tonnes DESC LIMIT 5"""),
("M127", ["JOIN", "IN", "GROUP BY"], "Columns: loyalty_tier, number of active shipments currently booked or in transit (status IN ('booked', 'in_transit')); ordered by count DESC, loyalty_tier.",
 """SELECT c.loyalty_tier, COUNT(*) AS active_shipments
FROM shipments s JOIN customers c ON c.customer_id = s.customer_id
WHERE s.status IN ('booked', 'in_transit') GROUP BY c.loyalty_tier ORDER BY active_shipments DESC, c.loyalty_tier"""),
("M128", ["multi-hop join", "conditional aggregation", "percentages"], "Columns: airline name, flown cargo legs, share on main deck in percent (main / flown * 100) rounded to 1 decimal; ordered by airline name.",
 """SELECT al.name AS airline_name, COUNT(*) AS flown_legs,
       ROUND(100.0 * SUM(CASE WHEN fc.deck = 'main' THEN 1 ELSE 0 END) / COUNT(*), 1) AS main_deck_pct
FROM flight_cargo fc JOIN flights f ON f.flight_id = fc.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN airlines al ON al.airline_id = a.airline_id
WHERE fc.leg_status = 'flown' GROUP BY al.airline_id, al.name ORDER BY airline_name"""),
("M129", ["JOIN", "WHERE", "IS NOT NULL"], "Columns: commodity_category, number of flown cargo legs carrying a security seal (seal_number IS NOT NULL); ordered by count DESC, commodity_category.",
 """SELECT s.commodity_category, COUNT(*) AS sealed_flown_legs
FROM flight_cargo fc JOIN shipments s ON s.shipment_id = fc.shipment_id
WHERE fc.leg_status = 'flown' AND fc.seal_number IS NOT NULL
GROUP BY s.commodity_category ORDER BY sealed_flown_legs DESC, s.commodity_category"""),
("M130", ["multi-hop join", "WHERE", "GROUP BY"], "Columns: origin airport iata_code, number of planned cargo legs (leg_status = 'planned') departing from there; ordered by count DESC, iata_code.",
 """SELECT ap.iata_code, COUNT(*) AS planned_legs
FROM flight_cargo fc JOIN flights f ON f.flight_id = fc.flight_id
JOIN airports ap ON ap.airport_id = f.origin_airport_id
WHERE fc.leg_status = 'planned' GROUP BY ap.airport_id, ap.iata_code ORDER BY planned_legs DESC, ap.iata_code"""),
("M131", ["JOIN", "SUM", "LIMIT"], "Columns: origin airport iata_code, SUM(total_volume_m3) of non-cancelled 'pharmaceuticals' shipments rounded to 1 decimal; top 5 origins.",
 """SELECT ap.iata_code, ROUND(SUM(s.total_volume_m3), 1) AS pharma_volume_m3
FROM shipments s JOIN airports ap ON ap.airport_id = s.origin_airport_id
WHERE s.commodity_category = 'pharmaceuticals' AND s.status <> 'cancelled'
GROUP BY ap.airport_id, ap.iata_code ORDER BY pharma_volume_m3 DESC LIMIT 5"""),
("M132", ["JOIN", "WHERE", "GROUP BY"], "Columns: customer is_known_shipper flag, number of dangerous-goods shipments (is_dangerous_goods = 1); ordered by is_known_shipper.",
 """SELECT c.is_known_shipper, COUNT(*) AS dg_shipments
FROM shipments s JOIN customers c ON c.customer_id = s.customer_id
WHERE s.is_dangerous_goods = 1 GROUP BY c.is_known_shipper ORDER BY c.is_known_shipper"""),
("M133", ["NOT EXISTS", "anti-join", "GROUP BY"], "Columns: loyalty_tier, number of customers who have never shipped 'pharmaceuticals'; ordered by loyalty_tier.",
 """SELECT c.loyalty_tier, COUNT(*) AS customers_without_pharma
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM shipments s WHERE s.customer_id = c.customer_id AND s.commodity_category = 'pharmaceuticals')
GROUP BY c.loyalty_tier ORDER BY c.loyalty_tier"""),
("M134", ["JOIN", "SUM", "LIMIT"], "Columns: customer name, country, delivered chargeable weight in tonnes (SUM(chargeable_weight_kg) / 1000.0) rounded to 1 decimal; top 5 customers.",
 """SELECT c.name, c.country, ROUND(SUM(s.chargeable_weight_kg) / 1000.0, 1) AS delivered_chargeable_tonnes
FROM shipments s JOIN customers c ON c.customer_id = s.customer_id
WHERE s.status = 'delivered' GROUP BY c.customer_id, c.name, c.country ORDER BY delivered_chargeable_tonnes DESC LIMIT 5"""),
("M135", ["multi-hop join", "WHERE", "GROUP BY"], "Columns: aircraft model, number of cargo legs using an 'RKN' ULD container; ordered by count DESC, model.",
 """SELECT t.model, COUNT(*) AS rkn_legs
FROM flight_cargo fc JOIN flights f ON f.flight_id = fc.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN aircraft_types t ON t.type_id = a.type_id
WHERE fc.uld_type = 'RKN' GROUP BY t.type_id, t.model ORDER BY rkn_legs DESC, t.model"""),
("M136", ["GROUP BY", "arithmetic expression", "AVG"], "Columns: commodity_category, average excess of chargeable over actual weight (AVG(chargeable_weight_kg - total_weight_kg)) on delivered shipments rounded to 1 decimal; ordered by excess DESC.",
 """SELECT commodity_category, ROUND(AVG(chargeable_weight_kg - total_weight_kg), 1) AS avg_volumetric_uplift_kg
FROM shipments WHERE status = 'delivered'
GROUP BY commodity_category ORDER BY avg_volumetric_uplift_kg DESC, commodity_category"""),
("M137", ["multi-hop join", "SUM", "ROUND"], "Columns: customer loyalty_tier, SUM(discount_usd) granted across their invoices rounded to 2 decimals; ordered by total DESC, loyalty_tier.",
 """SELECT c.loyalty_tier, ROUND(SUM(i.discount_usd), 2) AS total_discount_usd
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
GROUP BY c.loyalty_tier ORDER BY total_discount_usd DESC, c.loyalty_tier"""),
("M138", ["JOIN", "WHERE", "AVG"], "Columns: dg_class, number of invoices, AVG(dg_surcharge_usd) for dangerous-goods shipments (is_dangerous_goods = 1) rounded to 2 decimals; ordered by dg_class.",
 """SELECT s.dg_class, COUNT(*) AS invoices, ROUND(AVG(i.dg_surcharge_usd), 2) AS avg_dg_surcharge_usd
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id
WHERE s.is_dangerous_goods = 1 GROUP BY s.dg_class ORDER BY s.dg_class"""),
("M139", ["multi-hop join", "percentages", "date comparison"], "Columns: customer_type, total invoices, overdue invoice share in percent (status <> 'paid' AND due_date < '2025-12-20') rounded to 1 decimal; ordered by share DESC, customer_type.",
 """SELECT c.customer_type, COUNT(*) AS invoices,
       ROUND(100.0 * SUM(CASE WHEN i.status <> 'paid' AND i.due_date < '2025-12-20' THEN 1 ELSE 0 END) / COUNT(*), 1) AS overdue_pct
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
GROUP BY c.customer_type ORDER BY overdue_pct DESC, c.customer_type"""),
("M140", ["JOIN", "AVG", "ROUND"], "Columns: invoice sent_via channel, number of payments, AVG(bank_charges_usd) rounded to 2 decimals; ordered by avg DESC, sent_via.",
 """SELECT i.sent_via, COUNT(*) AS payments, ROUND(AVG(p.bank_charges_usd), 2) AS avg_bank_charge_usd
FROM payments p JOIN invoices i ON i.invoice_id = p.invoice_id
GROUP BY i.sent_via ORDER BY avg_bank_charge_usd DESC, i.sent_via"""),
("M141", ["JOIN", "COUNT", "SUM"], "Columns: customer sales_region, number of payments, SUM(bank_charges_usd) rounded to 2 decimals; ordered by bank charges DESC, sales_region.",
 """SELECT c.sales_region, COUNT(*) AS payments, ROUND(SUM(p.bank_charges_usd), 2) AS total_bank_charges_usd
FROM payments p JOIN customers c ON c.customer_id = p.customer_id
GROUP BY c.sales_region ORDER BY total_bank_charges_usd DESC, c.sales_region"""),
("M142", ["NOT EXISTS", "anti-join", "JOIN"], "Columns: commodity_category, number of invoices with no payment record at all; ordered by count DESC, commodity_category.",
 """SELECT s.commodity_category, COUNT(*) AS invoices_with_no_payment
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.invoice_id = i.invoice_id)
GROUP BY s.commodity_category ORDER BY invoices_with_no_payment DESC, s.commodity_category"""),
("M143", ["JOIN", "SUM", "LIMIT"], "Columns: customer name, country, SUM(amount_usd) of reconciled payments (is_reconciled = 1) rounded to 2 decimals; top 5 customers.",
 """SELECT c.name, c.country, ROUND(SUM(p.amount_usd), 2) AS reconciled_usd
FROM payments p JOIN customers c ON c.customer_id = p.customer_id
WHERE p.is_reconciled = 1 GROUP BY c.customer_id, c.name, c.country ORDER BY reconciled_usd DESC LIMIT 5"""),
("M144", ["WHERE", "GROUP BY", "SUM"], "Columns: original_currency, number of reconciled non-USD payments, SUM(original_amount) rounded to 2 decimals; ordered by count DESC, original_currency.",
 """SELECT original_currency, COUNT(*) AS payments, ROUND(SUM(original_amount), 2) AS total_original_amount
FROM payments WHERE is_reconciled = 1 AND original_currency <> 'USD'
GROUP BY original_currency ORDER BY payments DESC, original_currency"""),
("M145", ["JOIN", "date grouping", "SUM"], "Columns: month 'YYYY-MM' of issued_date, SUM(amount_usd) for 'express' shipment invoices rounded to 2 decimals; ordered by month.",
 """SELECT substr(i.issued_date, 1, 7) AS month, ROUND(SUM(i.amount_usd), 2) AS express_invoiced_usd
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id
WHERE s.service_level = 'express' GROUP BY substr(i.issued_date, 1, 7) ORDER BY month"""),
("M146", ["multi-hop join", "SUM", "expression"], "Columns: origin airport region, SUM(security_fee_usd + handling_fee_usd) across its invoices rounded to 2 decimals; ordered by total DESC, region.",
 """SELECT ap.region, ROUND(SUM(i.security_fee_usd + i.handling_fee_usd), 2) AS fee_total_usd
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN airports ap ON ap.airport_id = s.origin_airport_id
GROUP BY ap.region ORDER BY fee_total_usd DESC, ap.region"""),
("M147", ["JOIN", "GROUP BY"], "Columns: warehouse_type, number of warehouse-linked incidents; ordered by count DESC, warehouse_type.",
 """SELECT w.warehouse_type, COUNT(*) AS incidents
FROM incidents i JOIN warehouses w ON w.warehouse_id = i.warehouse_id
GROUP BY w.warehouse_type ORDER BY incidents DESC, w.warehouse_type"""),
("M148", ["JOIN", "conditional aggregation", "percentages"], "Columns: airport region, total incidents reported there, resolution rate in percent (resolved = 1 / all * 100) rounded to 1 decimal; ordered by resolution rate DESC, region.",
 """SELECT ap.region, COUNT(*) AS incidents,
       ROUND(100.0 * SUM(CASE WHEN i.resolved = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS resolved_pct
FROM incidents i JOIN airports ap ON ap.airport_id = i.airport_id
GROUP BY ap.region ORDER BY resolved_pct DESC, ap.region"""),
("M149", ["multi-hop join", "GROUP BY", "LIMIT"], "Columns: customer name, country, number of incidents on their shipment legs; top 5 customers.",
 """SELECT c.name, c.country, COUNT(*) AS incidents
FROM incidents i JOIN flight_cargo fc ON fc.flight_cargo_id = i.flight_cargo_id
JOIN shipments s ON s.shipment_id = fc.shipment_id JOIN customers c ON c.customer_id = s.customer_id
GROUP BY c.customer_id, c.name, c.country ORDER BY incidents DESC LIMIT 5"""),
("M150", ["JOIN", "AVG", "ROUND"], "Columns: incident_type, number of insurance claims, AVG(claimed_amount_usd) rounded to 2 decimals; ordered by count DESC, incident_type.",
 """SELECT inc.incident_type, COUNT(*) AS claims, ROUND(AVG(ic.claimed_amount_usd), 2) AS avg_claimed_usd
FROM insurance_claims ic JOIN incidents inc ON inc.incident_id = ic.incident_id
GROUP BY inc.incident_type ORDER BY claims DESC, inc.incident_type"""),
("M151", ["JOIN", "WHERE", "GROUP BY"], "Columns: customer_type, number of rejected insurance claims (status = 'rejected'); ordered by count DESC, customer_type.",
 """SELECT c.customer_type, COUNT(*) AS rejected_claims
FROM insurance_claims ic JOIN customers c ON c.customer_id = ic.customer_id
WHERE ic.status = 'rejected' GROUP BY c.customer_type ORDER BY rejected_claims DESC, c.customer_type"""),
("M152", ["WHERE", "GROUP BY", "SUM"], "Columns: insurer_name, number of approved or paid claims, SUM(deductible_usd) of them rounded to 2 decimals; ordered by count DESC, insurer_name.",
 """SELECT insurer_name, COUNT(*) AS accepted_claims, ROUND(SUM(deductible_usd), 2) AS total_deductible_usd
FROM insurance_claims WHERE status IN ('approved', 'paid')
GROUP BY insurer_name ORDER BY accepted_claims DESC, insurer_name"""),
("M153", ["JOIN", "WHERE", "GROUP BY"], "Columns: warehouse operator_name, number of customs declarations with status 'held' lodged at its warehouses; ordered by count DESC, operator_name.",
 """SELECT w.operator_name, COUNT(*) AS held_declarations
FROM customs_declarations cd JOIN warehouses w ON w.warehouse_id = cd.warehouse_id
WHERE cd.status = 'held' GROUP BY w.operator_name ORDER BY held_declarations DESC, w.operator_name"""),
("M154", ["multi-hop join", "SUM", "LIMIT"], "Columns: customer name, country, SUM(customs_value_usd) on import declarations rounded to 2 decimals; top 5 importing customers.",
 """SELECT c.name, c.country, ROUND(SUM(cd.customs_value_usd), 2) AS import_value_usd
FROM customs_declarations cd JOIN shipments s ON s.shipment_id = cd.shipment_id JOIN customers c ON c.customer_id = s.customer_id
WHERE cd.declaration_type = 'import'
GROUP BY c.customer_id, c.name, c.country ORDER BY import_value_usd DESC LIMIT 5"""),
("M155", ["WHERE", "conditional aggregation", "percentages"], "Columns: declaration_type, inspected declarations (inspection_required = 1), pass rate in percent (inspection_result = 'passed' / inspected * 100) rounded to 1 decimal; ordered by declaration_type.",
 """SELECT declaration_type, COUNT(*) AS inspected_declarations,
       ROUND(100.0 * SUM(CASE WHEN inspection_result = 'passed' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pass_rate_pct
FROM customs_declarations WHERE inspection_required = 1
GROUP BY declaration_type ORDER BY declaration_type"""),
("M156", ["JOIN", "WHERE", "GROUP BY"], "Columns: commodity_category, number of customs declarations with inspection_result 'discrepancy'; ordered by count DESC, commodity_category.",
 """SELECT s.commodity_category, COUNT(*) AS discrepancies
FROM customs_declarations cd JOIN shipments s ON s.shipment_id = cd.shipment_id
WHERE cd.inspection_result = 'discrepancy'
GROUP BY s.commodity_category ORDER BY discrepancies DESC, s.commodity_category"""),
("M157", ["JOIN", "WHERE", "GROUP BY"], "Columns: warehouse security_level, number of 'DLV' (delivery) tracking events at warehouses of that security level; ordered by security_level.",
 """SELECT w.security_level, COUNT(*) AS dlv_scans
FROM tracking_events te JOIN warehouses w ON w.warehouse_id = te.warehouse_id
WHERE te.event_code = 'DLV' GROUP BY w.security_level ORDER BY w.security_level"""),
("M158", ["JOIN", "IS NOT NULL", "AVG"], "Columns: commodity_category, number of temperature readings, AVG(temperature_c) rounded to 1 decimal; ordered by commodity_category.",
 """SELECT s.commodity_category, COUNT(*) AS readings, ROUND(AVG(te.temperature_c), 1) AS avg_temperature_c
FROM tracking_events te JOIN shipments s ON s.shipment_id = te.shipment_id
WHERE te.temperature_c IS NOT NULL GROUP BY s.commodity_category ORDER BY s.commodity_category"""),
("M159", ["JOIN", "WHERE", "LIMIT"], "Columns: airport iata_code, number of 'RCS' (goods acceptance) tracking scans there; top 5 airports.",
 """SELECT ap.iata_code, COUNT(*) AS rcs_scans
FROM tracking_events te JOIN airports ap ON ap.airport_id = te.airport_id
WHERE te.event_code = 'RCS' GROUP BY ap.airport_id, ap.iata_code ORDER BY rcs_scans DESC LIMIT 5"""),
("M160", ["multi-hop join", "WHERE", "GROUP BY"], "Columns: airline name, number of 'DEP' (departure) tracking scans on its flights; ordered by count DESC, airline name.",
 """SELECT al.name AS airline_name, COUNT(*) AS dep_scans
FROM tracking_events te JOIN flights f ON f.flight_id = te.flight_id
JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
WHERE te.event_code = 'DEP' GROUP BY al.airline_id, al.name ORDER BY dep_scans DESC, airline_name"""),
]

HARD += [
("H41", ["CTE", "ROW_NUMBER", "multi-hop join"], "Columns: sales_region, customer name, invoiced USD rounded to 2: per sales region the customer with the largest SUM(invoices.amount_usd) (ties: smaller customer_id); ordered by sales_region.",
 """WITH r AS (
  SELECT c.customer_id, c.name, c.sales_region, SUM(i.amount_usd) AS invoiced
  FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
  GROUP BY c.customer_id, c.name, c.sales_region
), k AS (
  SELECT r.*, ROW_NUMBER() OVER (PARTITION BY sales_region ORDER BY invoiced DESC, customer_id) AS rn FROM r
)
SELECT sales_region, name, ROUND(invoiced, 2) AS invoiced_usd FROM k WHERE rn = 1 ORDER BY sales_region"""),
("H42", ["CTE", "moving average", "window frame"], "Columns: month 'YYYY-MM' of uplift_time, fuel cost that month, 3-month moving average (this month and the 2 before; fewer at the start), both rounded to 2; ordered by month.",
 """WITH m AS (
  SELECT substr(uplift_time, 1, 7) AS month, SUM(total_cost_usd) AS cost FROM fuel_uplifts GROUP BY substr(uplift_time, 1, 7)
)
SELECT month, ROUND(cost, 2) AS fuel_cost_usd,
       ROUND(AVG(cost) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS moving_avg_3m_usd
FROM m ORDER BY month"""),
("H43", ["CTE", "LAG", "date arithmetic", "LIMIT"], "Columns: tail_number, longest gap in days between the start_time of two consecutive completed maintenance records of the same aircraft (rounded 1); the 5 aircraft with the longest gap.",
 """WITH g AS (
  SELECT aircraft_id,
         julianday(start_time) - julianday(LAG(start_time) OVER (PARTITION BY aircraft_id ORDER BY start_time)) AS gap_days
  FROM maintenance_records WHERE status = 'completed'
)
SELECT a.tail_number, ROUND(MAX(g.gap_days), 1) AS longest_gap_days
FROM g JOIN aircraft a ON a.aircraft_id = g.aircraft_id
GROUP BY a.aircraft_id, a.tail_number ORDER BY MAX(g.gap_days) DESC LIMIT 5"""),
("H44", ["CTE", "ROW_NUMBER", "SUM"], "Columns: airline name, captain employee_number, credited block hours (SUM(block_minutes_credited)/60 over completed assignments in the 'captain' duty role, rounded 1): per airline the captain with most hours (ties: employee_number); ordered by airline name.",
 """WITH h AS (
  SELECT m.airline_id, m.employee_number, SUM(ca.block_minutes_credited) AS minutes
  FROM crew_assignments ca JOIN crew_members m ON m.crew_member_id = ca.crew_member_id
  WHERE ca.duty_role = 'captain' AND ca.assignment_status = 'completed'
  GROUP BY m.crew_member_id, m.airline_id, m.employee_number
), r AS (
  SELECT h.*, ROW_NUMBER() OVER (PARTITION BY airline_id ORDER BY minutes DESC, employee_number) AS rn FROM h
)
SELECT al.name AS airline_name, r.employee_number, ROUND(r.minutes / 60.0, 1) AS block_hours
FROM r JOIN airlines al ON al.airline_id = r.airline_id WHERE r.rn = 1 ORDER BY airline_name"""),
("H45", ["conditional aggregation", "HAVING", "half-years"], "Columns: customer name, invoiced USD in H1 2025 (issued Jan-Jun), in H2 2025 (Jul-Dec), both rounded 2; customers whose H2 amount is more than 1.5 times the H1 amount; ordered by name.",
 """SELECT c.name,
       ROUND(SUM(CASE WHEN i.issued_date < '2025-07-01' THEN i.amount_usd ELSE 0 END), 2) AS h1_usd,
       ROUND(SUM(CASE WHEN i.issued_date >= '2025-07-01' THEN i.amount_usd ELSE 0 END), 2) AS h2_usd
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
WHERE i.issued_date >= '2025-01-01' AND i.issued_date < '2026-01-01'
GROUP BY c.customer_id, c.name
HAVING SUM(CASE WHEN i.issued_date >= '2025-07-01' THEN i.amount_usd ELSE 0 END)
     > 1.5 * SUM(CASE WHEN i.issued_date < '2025-07-01' THEN i.amount_usd ELSE 0 END)
ORDER BY c.name"""),
("H46", ["CTE", "aggregate before join", "LEFT JOIN", "LIMIT"], "Columns: customer name, open balance in USD = invoice amount minus payments received, summed over its invoices with status 'unpaid' or 'partially_paid' (rounded 2); the 5 customers with the largest open balance.",
 """WITH paid AS (
  SELECT invoice_id, SUM(amount_usd) AS paid_usd FROM payments GROUP BY invoice_id
)
SELECT c.name, ROUND(SUM(i.amount_usd - COALESCE(p.paid_usd, 0)), 2) AS open_balance_usd
FROM invoices i LEFT JOIN paid p ON p.invoice_id = i.invoice_id
JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
WHERE i.status IN ('unpaid', 'partially_paid')
GROUP BY c.customer_id, c.name ORDER BY open_balance_usd DESC LIMIT 5"""),
("H47", ["NOT EXISTS", "conditional aggregation", "percentage"], "Columns: model, completed flights, completed flights without any shipment leg, share of such empty flights in percent (rounded 1); ordered by model.",
 """SELECT t.model, COUNT(*) AS completed_flights,
       SUM(CASE WHEN NOT EXISTS (SELECT 1 FROM flight_cargo fc WHERE fc.flight_id = f.flight_id) THEN 1 ELSE 0 END) AS empty_flights,
       ROUND(100.0 * SUM(CASE WHEN NOT EXISTS (SELECT 1 FROM flight_cargo fc WHERE fc.flight_id = f.flight_id) THEN 1 ELSE 0 END) / COUNT(*), 1) AS empty_pct
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN aircraft_types t ON t.type_id = a.type_id
WHERE f.status = 'completed' GROUP BY t.type_id, t.model ORDER BY t.model"""),
("H48", ["two CTEs", "ratio of aggregates", "LIMIT"], "Columns: iata_code, shipments originating there (any status), incidents reported at that airport, incidents per 1000 originating shipments (rounded 2); the 5 airports with the highest rate.",
 """WITH s AS (
  SELECT origin_airport_id AS airport_id, COUNT(*) AS shipments FROM shipments GROUP BY origin_airport_id
), i AS (
  SELECT airport_id, COUNT(*) AS incidents FROM incidents GROUP BY airport_id
)
SELECT ap.iata_code, s.shipments, i.incidents, ROUND(1000.0 * i.incidents / s.shipments, 2) AS incidents_per_1000
FROM airports ap JOIN s ON s.airport_id = ap.airport_id JOIN i ON i.airport_id = ap.airport_id
ORDER BY incidents_per_1000 DESC LIMIT 5"""),
("H49", ["relational division", "HAVING COUNT DISTINCT", "scalar subquery"], "Columns: operator_name of warehouse operators that run at least one warehouse at every airport in region 'europe'; ordered.",
 """SELECT w.operator_name
FROM warehouses w JOIN airports ap ON ap.airport_id = w.airport_id
WHERE ap.region = 'europe'
GROUP BY w.operator_name
HAVING COUNT(DISTINCT w.airport_id) = (SELECT COUNT(*) FROM airports WHERE region = 'europe')
ORDER BY w.operator_name"""),
("H50", ["CTE", "DENSE_RANK", "second highest"], "Columns: commodity_category, awb_number, declared_value_usd of the shipment with the second-highest declared value in each category (any status); ordered by category.",
 """WITH r AS (
  SELECT commodity_category, awb_number, declared_value_usd,
         DENSE_RANK() OVER (PARTITION BY commodity_category ORDER BY declared_value_usd DESC) AS dr
  FROM shipments
)
SELECT commodity_category, awb_number, declared_value_usd FROM r WHERE dr = 2 ORDER BY commodity_category"""),
("H51", ["CTE", "window SUM", "share within group"], "Columns: airline name, model, completed flights of that airline on that model, share of the airline's completed flights in percent (rounded 1); ordered by airline name, flights DESC.",
 """WITH c AS (
  SELECT a.airline_id, t.model, COUNT(*) AS flights
  FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN aircraft_types t ON t.type_id = a.type_id
  WHERE f.status = 'completed' GROUP BY a.airline_id, t.model
)
SELECT al.name AS airline_name, c.model, c.flights,
       ROUND(100.0 * c.flights / SUM(c.flights) OVER (PARTITION BY c.airline_id), 1) AS share_pct
FROM c JOIN airlines al ON al.airline_id = c.airline_id ORDER BY airline_name, c.flights DESC"""),
("H52", ["CTE", "median", "ROW_NUMBER", "COUNT OVER"], "Columns: service_level, median chargeable_weight_kg of its delivered shipments (mean of the two middle values when the count is even, rounded 1); ordered by service_level.",
 """WITH o AS (
  SELECT service_level, chargeable_weight_kg,
         ROW_NUMBER() OVER (PARTITION BY service_level ORDER BY chargeable_weight_kg) AS rn,
         COUNT(*) OVER (PARTITION BY service_level) AS n
  FROM shipments WHERE status = 'delivered'
)
SELECT service_level, ROUND(AVG(chargeable_weight_kg), 1) AS median_chargeable_kg
FROM o WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY service_level ORDER BY service_level"""),
("H53", ["CTE", "ROW_NUMBER", "first per group"], "Columns: service_level of each customer's first shipment (earliest booking_date, ties by smaller shipment_id, any status), number of customers; ordered by service_level.",
 """WITH f AS (
  SELECT customer_id, service_level,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY booking_date, shipment_id) AS rn
  FROM shipments
)
SELECT service_level, COUNT(*) AS customers FROM f WHERE rn = 1 GROUP BY service_level ORDER BY service_level"""),
("H54", ["correlated subquery", "MIN", "date arithmetic"], "Columns: airline name, AOG maintenance events (completed, is_aog = 1) followed by a completed flight of the same aircraft, average hours from the maintenance end_time to that aircraft's first completed departure after it (rounded 1); ordered by airline name.",
 """WITH r AS (
  SELECT a.airline_id,
         (SELECT MIN(f.actual_departure) FROM flights f
          WHERE f.aircraft_id = m.aircraft_id AND f.status = 'completed' AND f.actual_departure >= m.end_time) AS next_departure,
         m.end_time
  FROM maintenance_records m JOIN aircraft a ON a.aircraft_id = m.aircraft_id
  WHERE m.is_aog = 1 AND m.status = 'completed'
)
SELECT al.name AS airline_name, COUNT(*) AS aog_events,
       ROUND(AVG((julianday(next_departure) - julianday(end_time)) * 24), 1) AS avg_hours_to_next_departure
FROM r JOIN airlines al ON al.airline_id = r.airline_id
WHERE next_departure IS NOT NULL GROUP BY al.airline_id, al.name ORDER BY airline_name"""),
("H55", ["CTE", "running total", "strftime"], "Columns: year of created_date, customers created that year, cumulative customers up to that year; ordered by year.",
 """WITH y AS (
  SELECT substr(created_date, 1, 4) AS year, COUNT(*) AS new_customers FROM customers GROUP BY substr(created_date, 1, 4)
)
SELECT year, new_customers, SUM(new_customers) OVER (ORDER BY year) AS cumulative_customers FROM y ORDER BY year"""),
("H56", ["CTE", "ROW_NUMBER", "top N per group"], "Columns: airline name, origin iata_code, destination iata_code, completed flights: each airline's 3 busiest directed routes (ties: origin code, then destination code); ordered by airline name, flights DESC, origin, destination.",
 """WITH c AS (
  SELECT a.airline_id, o.iata_code AS origin, d.iata_code AS destination, COUNT(*) AS flights
  FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id
  JOIN airports o ON o.airport_id = f.origin_airport_id JOIN airports d ON d.airport_id = f.destination_airport_id
  WHERE f.status = 'completed' GROUP BY a.airline_id, o.iata_code, d.iata_code
), r AS (
  SELECT c.*, ROW_NUMBER() OVER (PARTITION BY airline_id ORDER BY flights DESC, origin, destination) AS rn FROM c
)
SELECT al.name AS airline_name, r.origin, r.destination, r.flights
FROM r JOIN airlines al ON al.airline_id = r.airline_id WHERE r.rn <= 3
ORDER BY airline_name, r.flights DESC, r.origin, r.destination"""),
("H57", ["conditional aggregation", "HAVING", "percentage"], "Columns: employee_number, completed pilot duties (duty_role captain or first_officer), pilot-flying share in percent (rounded 1); pilots with at least 20 such duties and a share below 35%; ordered by share, employee_number.",
 """SELECT m.employee_number, COUNT(*) AS pilot_duties,
       ROUND(100.0 * SUM(ca.is_pilot_flying) / COUNT(*), 1) AS pilot_flying_pct
FROM crew_assignments ca JOIN crew_members m ON m.crew_member_id = ca.crew_member_id
WHERE ca.assignment_status = 'completed' AND ca.duty_role IN ('captain', 'first_officer')
GROUP BY m.crew_member_id, m.employee_number
HAVING COUNT(*) >= 20 AND 100.0 * SUM(ca.is_pilot_flying) / COUNT(*) < 35
ORDER BY pilot_flying_pct, m.employee_number"""),
("H58", ["CASE buckets", "date arithmetic", "GROUP BY expression"], "Columns: ageing bucket of invoices with status not 'paid' by days past due_date on 2025-12-20 ('not due', '1-30', '31-60', '61+'), number of invoices, SUM(amount_usd) rounded 2; ordered by the bucket order above.",
 """WITH b AS (
  SELECT amount_usd,
         CASE WHEN julianday('2025-12-20') - julianday(due_date) <= 0 THEN 'not due'
              WHEN julianday('2025-12-20') - julianday(due_date) <= 30 THEN '1-30'
              WHEN julianday('2025-12-20') - julianday(due_date) <= 60 THEN '31-60'
              ELSE '61+' END AS bucket
  FROM invoices WHERE status <> 'paid'
)
SELECT bucket, COUNT(*) AS invoices, ROUND(SUM(amount_usd), 2) AS amount_usd FROM b GROUP BY bucket
ORDER BY CASE bucket WHEN 'not due' THEN 0 WHEN '1-30' THEN 1 WHEN '31-60' THEN 2 ELSE 3 END"""),
("H59", ["CTE", "ROW_NUMBER", "month grouping"], "Columns: airline name, month 'YYYY-MM' (by actual_departure) with the most completed flights for that airline (ties: earlier month), completed flights that month; ordered by airline name.",
 """WITH c AS (
  SELECT a.airline_id, substr(f.actual_departure, 1, 7) AS month, COUNT(*) AS flights
  FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id
  WHERE f.status = 'completed' GROUP BY a.airline_id, substr(f.actual_departure, 1, 7)
), r AS (
  SELECT c.*, ROW_NUMBER() OVER (PARTITION BY airline_id ORDER BY flights DESC, month) AS rn FROM c
)
SELECT al.name AS airline_name, r.month, r.flights FROM r JOIN airlines al ON al.airline_id = r.airline_id
WHERE r.rn = 1 ORDER BY airline_name"""),
("H60", ["two-level aggregation", "join multiplication trap"], "Columns: model, average number of crew assigned per completed flight (rounded 2); ordered by model.",
 """WITH c AS (
  SELECT ca.flight_id, COUNT(*) AS crew FROM crew_assignments ca GROUP BY ca.flight_id
)
SELECT t.model, ROUND(AVG(c.crew), 2) AS avg_crew_per_flight
FROM flights f JOIN c ON c.flight_id = f.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN aircraft_types t ON t.type_id = a.type_id
WHERE f.status = 'completed' GROUP BY t.type_id, t.model ORDER BY t.model"""),
("H61", ["multi-hop join", "ratio of sums"], "Columns: model, fuel burned per 100 km over completed flights with a fuel uplift = SUM(fuel_burned_kg) / SUM(distance_km) * 100 (rounded 1); ordered by the ratio DESC.",
 """SELECT t.model, ROUND(SUM(fu.fuel_burned_kg) * 100.0 / SUM(f.distance_km), 1) AS fuel_kg_per_100km
FROM fuel_uplifts fu JOIN flights f ON f.flight_id = fu.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN aircraft_types t ON t.type_id = a.type_id
WHERE f.status = 'completed' GROUP BY t.type_id, t.model ORDER BY fuel_kg_per_100km DESC"""),
("H62", ["JOIN", "conditional aggregation", "HAVING", "LIMIT"], "Columns: customer name, payments, share of payments made after the invoice's due_date in percent (rounded 1); customers with at least 30 payments; the 5 with the highest late share.",
 """SELECT c.name, COUNT(*) AS payments,
       ROUND(100.0 * SUM(CASE WHEN p.payment_date > i.due_date THEN 1 ELSE 0 END) / COUNT(*), 1) AS late_pct
FROM payments p JOIN invoices i ON i.invoice_id = p.invoice_id JOIN customers c ON c.customer_id = p.customer_id
GROUP BY c.customer_id, c.name HAVING COUNT(*) >= 30
ORDER BY 100.0 * SUM(CASE WHEN p.payment_date > i.due_date THEN 1 ELSE 0 END) / COUNT(*) DESC LIMIT 5"""),
("H63", ["self-join", "COUNT DISTINCT", "HAVING"], "Columns: captain employee_number, number of different first officers flown with (completed assignments, roles captain and first_officer on the same flight); captains with at least 11; ordered by count DESC, employee_number.",
 """SELECT m.employee_number, COUNT(DISTINCT fo.crew_member_id) AS distinct_first_officers
FROM crew_assignments cp
JOIN crew_assignments fo ON fo.flight_id = cp.flight_id AND fo.duty_role = 'first_officer' AND fo.assignment_status = 'completed'
JOIN crew_members m ON m.crew_member_id = cp.crew_member_id
WHERE cp.duty_role = 'captain' AND cp.assignment_status = 'completed'
GROUP BY m.crew_member_id, m.employee_number HAVING COUNT(DISTINCT fo.crew_member_id) >= 11
ORDER BY distinct_first_officers DESC, m.employee_number"""),
("H64", ["scalar subquery", "HAVING", "comparison with overall average"], "Columns: destination iata_code, average arrival delay in minutes of completed flights there (rounded 1); only airports whose average is above the average over all completed flights; ordered by delay DESC.",
 """SELECT ap.iata_code, ROUND(AVG((julianday(f.actual_arrival) - julianday(f.scheduled_arrival)) * 1440), 1) AS avg_arrival_delay_min
FROM flights f JOIN airports ap ON ap.airport_id = f.destination_airport_id
WHERE f.status = 'completed'
GROUP BY ap.airport_id, ap.iata_code
HAVING AVG((julianday(f.actual_arrival) - julianday(f.scheduled_arrival)) * 1440)
     > (SELECT AVG((julianday(actual_arrival) - julianday(scheduled_arrival)) * 1440) FROM flights WHERE status = 'completed')
ORDER BY avg_arrival_delay_min DESC"""),
("H65", ["CTE", "COUNT DISTINCT", "date()", "LIMIT"], "Columns: tail_number, completed block hours per day flown = SUM(actual arrival - actual departure in hours) / number of distinct actual_departure dates (rounded 2); the 5 highest.",
 """SELECT a.tail_number,
       ROUND(SUM((julianday(f.actual_arrival) - julianday(f.actual_departure)) * 24)
             / COUNT(DISTINCT date(f.actual_departure)), 2) AS block_hours_per_day
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id
WHERE f.status = 'completed' GROUP BY a.aircraft_id, a.tail_number ORDER BY block_hours_per_day DESC LIMIT 5"""),
("H66", ["self-join", "date arithmetic", "HAVING"], "Columns: customs_country of the import declaration, shipments with a cleared export and a cleared import declaration, average hours from the export's cleared_at to the import's cleared_at (rounded 1); countries with at least 100 such shipments; ordered by hours DESC, country.",
 """SELECT im.customs_country, COUNT(*) AS shipments,
       ROUND(AVG((julianday(im.cleared_at) - julianday(ex.cleared_at)) * 24), 1) AS avg_hours_export_to_import
FROM customs_declarations im
JOIN customs_declarations ex ON ex.shipment_id = im.shipment_id AND ex.declaration_type = 'export' AND ex.status = 'cleared'
WHERE im.declaration_type = 'import' AND im.status = 'cleared'
GROUP BY im.customs_country HAVING COUNT(*) >= 100 ORDER BY avg_hours_export_to_import DESC, im.customs_country"""),
("H67", ["JOIN events", "date arithmetic", "MAX"], "Columns: service_level, shipments handed over (with a DLV event), average days from booking_date to the DLV event time (rounded 2), longest such time in days (rounded 2); ordered by service_level.",
 """SELECT s.service_level, COUNT(*) AS handed_over,
       ROUND(AVG(julianday(te.event_time) - julianday(s.booking_date)), 2) AS avg_days_to_handover,
       ROUND(MAX(julianday(te.event_time) - julianday(s.booking_date)), 2) AS max_days_to_handover
FROM shipments s JOIN tracking_events te ON te.shipment_id = s.shipment_id AND te.event_code = 'DLV'
GROUP BY s.service_level ORDER BY s.service_level"""),
("H68", ["multi-hop join", "date arithmetic", "conditional aggregation"], "Columns: insurer_name, claims, average days from the incident's reported_at to the claim's filed_date (rounded 1), share of claims with status 'paid' in percent (rounded 1); ordered by insurer_name.",
 """SELECT ic.insurer_name, COUNT(*) AS claims,
       ROUND(AVG(julianday(ic.filed_date) - julianday(i.reported_at)), 1) AS avg_days_to_file,
       ROUND(100.0 * SUM(CASE WHEN ic.status = 'paid' THEN 1 ELSE 0 END) / COUNT(*), 1) AS paid_pct
FROM insurance_claims ic JOIN incidents i ON i.incident_id = ic.incident_id
GROUP BY ic.insurer_name ORDER BY ic.insurer_name"""),
("H69", ["CTE", "DENSE_RANK", "top N per group with ties"], "Columns: sales_region, customer name, non-cancelled shipments, dense rank within the region: customers ranked 1 to 2 by shipments in their sales region (ties share a rank); ordered by region, rank, name.",
 """WITH c AS (
  SELECT cu.sales_region, cu.name, COUNT(*) AS shipments
  FROM shipments s JOIN customers cu ON cu.customer_id = s.customer_id
  WHERE s.status <> 'cancelled' GROUP BY cu.customer_id, cu.sales_region, cu.name
), r AS (
  SELECT c.*, DENSE_RANK() OVER (PARTITION BY sales_region ORDER BY shipments DESC) AS region_rank FROM c
)
SELECT sales_region, name, shipments, region_rank FROM r WHERE region_rank <= 2 ORDER BY sales_region, region_rank, name"""),
("H70", ["strftime('%w')", "CASE", "GROUP BY expression"], "Columns: weekday number of scheduled_departure (0 = Sunday ... 6 = Saturday), completed flights, average departure delay in minutes (rounded 1); ordered by weekday number.",
 """SELECT CAST(strftime('%w', scheduled_departure) AS INTEGER) AS weekday, COUNT(*) AS completed_flights,
       ROUND(AVG((julianday(actual_departure) - julianday(scheduled_departure)) * 1440), 1) AS avg_departure_delay_min
FROM flights WHERE status = 'completed' GROUP BY CAST(strftime('%w', scheduled_departure) AS INTEGER) ORDER BY weekday"""),
("H71", ["CTE", "COUNT DISTINCT", "two-level aggregation"], "Columns: airline name, completed flights carrying shipments of at least 3 different customers; ordered by count DESC, name.",
 """WITH m AS (
  SELECT fc.flight_id FROM flight_cargo fc JOIN shipments s ON s.shipment_id = fc.shipment_id
  GROUP BY fc.flight_id HAVING COUNT(DISTINCT s.customer_id) >= 3
)
SELECT al.name AS airline_name, COUNT(*) AS multi_customer_flights
FROM m JOIN flights f ON f.flight_id = m.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN airlines al ON al.airline_id = a.airline_id
WHERE f.status = 'completed' GROUP BY al.airline_id, al.name ORDER BY multi_customer_flights DESC, airline_name"""),
("H72", ["CTE", "NTILE", "share of total"], "Columns: revenue quintile (NTILE(5) over customers by invoiced USD DESC, ties by customer_id; 1 = top), customers in it, invoiced USD (rounded 2), share of all invoiced revenue in percent (rounded 1); ordered by quintile.",
 """WITH r AS (
  SELECT s.customer_id, SUM(i.amount_usd) AS revenue
  FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id GROUP BY s.customer_id
), q AS (
  SELECT r.*, NTILE(5) OVER (ORDER BY revenue DESC, customer_id) AS quintile FROM r
)
SELECT quintile, COUNT(*) AS customers, ROUND(SUM(revenue), 2) AS invoiced_usd,
       ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM r), 1) AS share_pct
FROM q GROUP BY quintile ORDER BY quintile"""),
("H73", ["anti-join", "NOT EXISTS", "GROUP BY"], "Columns: origin iata_code, temperature-controlled shipments (any status) originating there; only airports without any 'cold_chain' warehouse; ordered by count DESC, iata_code.",
 """SELECT ap.iata_code, COUNT(*) AS temp_controlled_shipments
FROM shipments s JOIN airports ap ON ap.airport_id = s.origin_airport_id
WHERE s.is_temperature_controlled = 1
  AND NOT EXISTS (SELECT 1 FROM warehouses w WHERE w.airport_id = ap.airport_id AND w.warehouse_type = 'cold_chain')
GROUP BY ap.airport_id, ap.iata_code ORDER BY temp_controlled_shipments DESC, ap.iata_code"""),
("H74", ["WITH RECURSIVE", "LEFT JOIN", "zero-filled series"], "Columns: every month '2025-01' to '2025-12', number of flights with cancellation_reason 'weather' scheduled that month (0 when none); ordered by month.",
 """WITH RECURSIVE months(m) AS (
  SELECT '2025-01-01' UNION ALL SELECT date(m, '+1 month') FROM months WHERE m < '2025-12-01'
)
SELECT substr(months.m, 1, 7) AS month, COUNT(f.flight_id) AS weather_cancellations
FROM months LEFT JOIN flights f
  ON substr(f.scheduled_departure, 1, 7) = substr(months.m, 1, 7) AND f.cancellation_reason = 'weather'
GROUP BY months.m ORDER BY month"""),
("H75", ["gaps and islands", "ROW_NUMBER", "julianday"], "Columns: tail_number, longest run of consecutive calendar days with at least one completed departure (by date of actual_departure); aircraft with a run of at least 3 days; ordered by run DESC, tail_number.",
 """WITH d AS (
  SELECT DISTINCT aircraft_id, date(actual_departure) AS day FROM flights WHERE status = 'completed'
), g AS (
  SELECT aircraft_id, day,
         julianday(day) - ROW_NUMBER() OVER (PARTITION BY aircraft_id ORDER BY day) AS grp
  FROM d
), runs AS (
  SELECT aircraft_id, grp, COUNT(*) AS run_days FROM g GROUP BY aircraft_id, grp
)
SELECT a.tail_number, MAX(r.run_days) AS longest_run_days
FROM runs r JOIN aircraft a ON a.aircraft_id = r.aircraft_id
GROUP BY a.aircraft_id, a.tail_number HAVING MAX(r.run_days) >= 3 ORDER BY longest_run_days DESC, a.tail_number"""),
("H76", ["CTE", "AVG OVER PARTITION", "comparison with group average"], "Columns: customer name, customer_type, average invoice amount_usd of the customer, average over the customers of the same type (mean of the customer averages), both rounded 2; customers at least 1.5 times their type average; ordered by customer_type, name.",
 """WITH c AS (
  SELECT cu.customer_id, cu.name, cu.customer_type, AVG(i.amount_usd) AS avg_invoice
  FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers cu ON cu.customer_id = s.customer_id
  GROUP BY cu.customer_id, cu.name, cu.customer_type
), t AS (
  SELECT c.*, AVG(avg_invoice) OVER (PARTITION BY customer_type) AS type_avg FROM c
)
SELECT name, customer_type, ROUND(avg_invoice, 2) AS avg_invoice_usd, ROUND(type_avg, 2) AS type_avg_usd
FROM t WHERE avg_invoice >= 1.5 * type_avg ORDER BY customer_type, name"""),
("H77", ["date arithmetic", "conditional aggregation", "resolved only"], "Columns: severity, resolved incidents, average days from reported_at to resolved_at (rounded 1), share resolved within 30 days in percent (rounded 1); ordered by severity.",
 """SELECT severity, COUNT(*) AS resolved_incidents,
       ROUND(AVG(julianday(resolved_at) - julianday(reported_at)), 1) AS avg_days_to_resolve,
       ROUND(100.0 * SUM(CASE WHEN julianday(resolved_at) - julianday(reported_at) <= 30 THEN 1 ELSE 0 END) / COUNT(*), 1) AS within_30d_pct
FROM incidents WHERE resolved = 1 GROUP BY severity ORDER BY severity"""),
("H78", ["CTE", "ROW_NUMBER", "derived ratio"], "Columns: commodity_category, awb_number, invoice USD per chargeable kg (amount_usd / chargeable_weight_kg, rounded 2): per category the invoiced shipment with the highest yield (ties: smaller shipment_id); ordered by category.",
 """WITH y AS (
  SELECT s.commodity_category, s.awb_number, s.shipment_id, i.amount_usd / s.chargeable_weight_kg AS usd_per_kg
  FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id
), r AS (
  SELECT y.*, ROW_NUMBER() OVER (PARTITION BY commodity_category ORDER BY usd_per_kg DESC, shipment_id) AS rn FROM y
)
SELECT commodity_category, awb_number, ROUND(usd_per_kg, 2) AS usd_per_chargeable_kg FROM r WHERE rn = 1 ORDER BY commodity_category"""),
("H79", ["CTE", "window SUM", "market share"], "Columns: month 'YYYY-MM' (Oct-Dec 2025, by actual_departure), airline name, completed flights, share of that month's completed flights in percent (rounded 1); ordered by month, flights DESC, airline name.",
 """WITH c AS (
  SELECT substr(f.actual_departure, 1, 7) AS month, a.airline_id, COUNT(*) AS flights
  FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id
  WHERE f.status = 'completed' AND f.actual_departure >= '2025-10-01' AND f.actual_departure < '2026-01-01'
  GROUP BY substr(f.actual_departure, 1, 7), a.airline_id
)
SELECT c.month, al.name AS airline_name, c.flights,
       ROUND(100.0 * c.flights / SUM(c.flights) OVER (PARTITION BY c.month), 1) AS share_pct
FROM c JOIN airlines al ON al.airline_id = c.airline_id ORDER BY c.month, c.flights DESC, airline_name"""),
("H80", ["self-join on legs", "multi-hop join", "GROUP BY"], "Columns: airline name of leg 1, number of two-leg shipments whose leg 2 is flown by a different airline (interline); ordered by count DESC, name.",
 """SELECT al.name AS first_leg_airline, COUNT(*) AS interline_shipments
FROM flight_cargo l1
JOIN flight_cargo l2 ON l2.shipment_id = l1.shipment_id AND l2.leg_number = 2
JOIN flights f1 ON f1.flight_id = l1.flight_id JOIN aircraft a1 ON a1.aircraft_id = f1.aircraft_id
JOIN flights f2 ON f2.flight_id = l2.flight_id JOIN aircraft a2 ON a2.aircraft_id = f2.aircraft_id
JOIN airlines al ON al.airline_id = a1.airline_id
WHERE l1.leg_number = 1 AND a1.airline_id <> a2.airline_id
GROUP BY al.airline_id, al.name ORDER BY interline_shipments DESC, first_leg_airline"""),
("H81", ["CTE", "ROW_NUMBER", "date arithmetic"], "Columns: airline name, tail_number, completed block hours rounded to 1 decimal: per airline the aircraft with the most completed actual block hours (ties: smaller tail_number); ordered by airline name.",
 """WITH h AS (
  SELECT f.aircraft_id, SUM((julianday(f.actual_arrival) - julianday(f.actual_departure)) * 24) AS hrs
  FROM flights f WHERE f.status = 'completed' GROUP BY f.aircraft_id
), r AS (
  SELECT al.name AS airline_name, a.tail_number, ROUND(h.hrs, 1) AS block_hours,
         ROW_NUMBER() OVER (PARTITION BY al.airline_id ORDER BY h.hrs DESC, a.tail_number) AS rn
  FROM h JOIN aircraft a ON a.aircraft_id = h.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
)
SELECT airline_name, tail_number, block_hours FROM r WHERE rn = 1 ORDER BY airline_name"""),
("H82", ["CTE", "ROW_NUMBER", "JOIN x2"], "Columns: origin iata_code, destination iata_code, completed flights: per origin airport its single most-flown destination (ties: destination code); ordered by origin iata_code.",
 """WITH c AS (
  SELECT f.origin_airport_id, f.destination_airport_id, COUNT(*) AS flights
  FROM flights f WHERE f.status = 'completed' GROUP BY f.origin_airport_id, f.destination_airport_id
), r AS (
  SELECT o.iata_code AS origin, d.iata_code AS destination, c.flights,
         ROW_NUMBER() OVER (PARTITION BY c.origin_airport_id ORDER BY c.flights DESC, d.iata_code) AS rn
  FROM c JOIN airports o ON o.airport_id = c.origin_airport_id JOIN airports d ON d.airport_id = c.destination_airport_id
)
SELECT origin, destination, flights FROM r WHERE rn = 1 ORDER BY origin"""),
("H83", ["CTE", "running total", "LAG"], "Columns: month 'YYYY-MM' of actual_departure, completed flights, cumulative year-to-date flights, month-over-month percent change rounded to 1 decimal (NULL for first month); ordered by month.",
 """WITH m AS (
  SELECT substr(actual_departure, 1, 7) AS month, COUNT(*) AS flights
  FROM flights WHERE status = 'completed' GROUP BY substr(actual_departure, 1, 7)
)
SELECT month, flights, SUM(flights) OVER (ORDER BY month) AS ytd_flights,
       ROUND(100.0 * (flights - LAG(flights) OVER (ORDER BY month)) / LAG(flights) OVER (ORDER BY month), 1) AS mom_pct
FROM m ORDER BY month"""),
("H84", ["CTE", "ROW_NUMBER", "top N per group"], "Columns: airline name, tail_number, total distance_km: each airline's top 2 aircraft by total completed flight distance (ties: smaller tail_number); ordered by airline name, distance DESC, tail_number.",
 """WITH d AS (
  SELECT a.airline_id, a.tail_number, SUM(f.distance_km) AS total_km
  FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id
  WHERE f.status = 'completed' GROUP BY a.aircraft_id, a.airline_id, a.tail_number
), r AS (
  SELECT al.name AS airline_name, d.tail_number, d.total_km,
         ROW_NUMBER() OVER (PARTITION BY d.airline_id ORDER BY d.total_km DESC, d.tail_number) AS rn
  FROM d JOIN airlines al ON al.airline_id = d.airline_id
)
SELECT airline_name, tail_number, total_km FROM r WHERE rn <= 2 ORDER BY airline_name, total_km DESC, tail_number"""),
("H85", ["CTE", "anti-fanout aggregation", "AVG"], "Columns: aircraft model, flown cargo-carrying completed flights, average payload load factor in percent (SUM(shipment total_weight_kg) / max_payload_kg * 100 per flight) rounded to 1 decimal; ordered DESC.",
 """WITH w AS (
  SELECT fc.flight_id, SUM(s.total_weight_kg) AS load_kg
  FROM flight_cargo fc JOIN shipments s ON s.shipment_id = fc.shipment_id
  WHERE fc.leg_status = 'flown' GROUP BY fc.flight_id
)
SELECT t.model, COUNT(*) AS flights, ROUND(AVG(100.0 * w.load_kg / t.max_payload_kg), 1) AS avg_payload_pct
FROM w JOIN flights f ON f.flight_id = w.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN aircraft_types t ON t.type_id = a.type_id
WHERE f.status = 'completed' GROUP BY t.type_id, t.model ORDER BY avg_payload_pct DESC, t.model"""),
("H86", ["CTE", "anti-fanout aggregation", "HAVING-style threshold"], "Columns: aircraft model, number of completed flights whose loaded cargo weight (SUM(total_weight_kg) on flown legs) exceeded 70% of max_payload_kg; models with none omitted; ordered by count DESC, model.",
 """WITH w AS (
  SELECT fc.flight_id, SUM(s.total_weight_kg) AS load_kg
  FROM flight_cargo fc JOIN shipments s ON s.shipment_id = fc.shipment_id
  WHERE fc.leg_status = 'flown' GROUP BY fc.flight_id
)
SELECT t.model, COUNT(*) AS high_load_flights
FROM w JOIN flights f ON f.flight_id = w.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN aircraft_types t ON t.type_id = a.type_id
WHERE f.status = 'completed' AND w.load_kg > 0.70 * t.max_payload_kg
GROUP BY t.type_id, t.model ORDER BY high_load_flights DESC, t.model"""),
("H87", ["relational division", "COUNT DISTINCT", "subquery"], "Column: airline name of airlines whose completed flights have landed in every airport region; ordered by airline name.",
 """SELECT al.name AS airline_name
FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
JOIN airports d ON d.airport_id = f.destination_airport_id
WHERE f.status = 'completed'
GROUP BY al.airline_id, al.name
HAVING COUNT(DISTINCT d.region) = (SELECT COUNT(DISTINCT region) FROM airports)
ORDER BY airline_name"""),
("H88", ["CTE", "LAG", "date arithmetic"], "Columns: airport iata_code, turnaround count, average turnaround hours (actual departure minus previous completed arrival of the same aircraft when the previous arrival was at that same airport) rounded to 1 decimal; airports with at least 20 turnarounds; ordered DESC.",
 """WITH s AS (
  SELECT f.origin_airport_id, f.actual_departure,
         LAG(f.actual_arrival) OVER (PARTITION BY f.aircraft_id ORDER BY f.actual_departure) AS prev_arr,
         LAG(f.destination_airport_id) OVER (PARTITION BY f.aircraft_id ORDER BY f.actual_departure) AS prev_dest
  FROM flights f WHERE f.status = 'completed'
)
SELECT ap.iata_code, COUNT(*) AS turns,
       ROUND(AVG((julianday(s.actual_departure) - julianday(s.prev_arr)) * 24), 1) AS avg_turn_hours
FROM s JOIN airports ap ON ap.airport_id = s.origin_airport_id
WHERE s.prev_arr IS NOT NULL AND s.prev_dest = s.origin_airport_id
GROUP BY ap.airport_id, ap.iata_code HAVING COUNT(*) >= 20 ORDER BY avg_turn_hours DESC, ap.iata_code"""),
("H89", ["CTE", "conditional aggregation", "date comparison"], "Columns: origin iata_code, Q1 2025 avg departure delay in min, Q4 2025 avg departure delay in min (completed flights by actual_departure, rounded 1); only airports where Q4 delay > Q1 delay; ordered by iata_code.",
 """WITH q AS (
  SELECT ap.iata_code,
         AVG(CASE WHEN f.actual_departure >= '2025-01-01' AND f.actual_departure < '2025-04-01'
                  THEN (julianday(f.actual_departure) - julianday(f.scheduled_departure)) * 1440 END) AS q1_delay,
         AVG(CASE WHEN f.actual_departure >= '2025-10-01' AND f.actual_departure < '2026-01-01'
                  THEN (julianday(f.actual_departure) - julianday(f.scheduled_departure)) * 1440 END) AS q4_delay
  FROM flights f JOIN airports ap ON ap.airport_id = f.origin_airport_id
  WHERE f.status = 'completed' GROUP BY ap.airport_id, ap.iata_code
)
SELECT iata_code, ROUND(q1_delay, 1) AS q1_delay_min, ROUND(q4_delay, 1) AS q4_delay_min
FROM q WHERE q4_delay > q1_delay ORDER BY iata_code"""),
("H90", ["CTE", "CASE bucketing", "percentages"], "Columns: build-year cohort ('Before 2010', '2010-2017', '2018+'), distinct aircraft, completed + cancelled flights, cancellation rate in percent rounded to 1 decimal; ordered by rate DESC, cohort.",
 """WITH fl AS (
  SELECT a.aircraft_id,
         CASE WHEN a.year_manufactured < 2010 THEN 'Before 2010'
              WHEN a.year_manufactured <= 2017 THEN '2010-2017' ELSE '2018+' END AS cohort,
         f.status
  FROM aircraft a JOIN flights f ON f.aircraft_id = a.aircraft_id
  WHERE f.status IN ('completed', 'cancelled')
)
SELECT cohort, COUNT(DISTINCT aircraft_id) AS aircraft, COUNT(*) AS decided_flights,
       ROUND(100.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*), 1) AS cancel_pct
FROM fl GROUP BY cohort ORDER BY cancel_pct DESC, cohort"""),
("H91", ["CTE", "LEAD", "GROUP BY"], "Columns: airline name, number of completed flights whose immediate next completed flight by the same aircraft is the exact reverse airport pair (direct return sector); ordered by count DESC, name.",
 """WITH s AS (
  SELECT a.airline_id, f.origin_airport_id, f.destination_airport_id,
         LEAD(f.origin_airport_id) OVER (PARTITION BY f.aircraft_id ORDER BY f.actual_departure) AS next_orig,
         LEAD(f.destination_airport_id) OVER (PARTITION BY f.aircraft_id ORDER BY f.actual_departure) AS next_dest
  FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id WHERE f.status = 'completed'
)
SELECT al.name AS airline_name, COUNT(*) AS direct_returns
FROM s JOIN airlines al ON al.airline_id = s.airline_id
WHERE s.next_orig = s.destination_airport_id AND s.next_dest = s.origin_airport_id
GROUP BY al.airline_id, al.name ORDER BY direct_returns DESC, airline_name"""),
("H92", ["CTE", "window SUM", "partition share"], "Columns: model, flight_type, completed flights, share of that model's completed flights in percent rounded to 1 decimal; ordered by model, flight_type.",
 """WITH c AS (
  SELECT t.model, f.flight_type, COUNT(*) AS flights
  FROM flights f JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN aircraft_types t ON t.type_id = a.type_id
  WHERE f.status = 'completed' GROUP BY t.model, f.flight_type
)
SELECT model, flight_type, flights, ROUND(100.0 * flights / SUM(flights) OVER (PARTITION BY model), 1) AS share_pct
FROM c ORDER BY model, flight_type"""),
("H93", ["recursive CTE", "LEFT JOIN", "date arithmetic"], "Columns: every month '2025-01' to '2025-12', count of completed flights departing more than 60 minutes after schedule (0 if none); ordered by month.",
 """WITH RECURSIVE months(m) AS (
  SELECT '2025-01-01' UNION ALL SELECT date(m, '+1 month') FROM months WHERE m < '2025-12-01'
)
SELECT substr(months.m, 1, 7) AS month, COUNT(f.flight_id) AS over_60m_late
FROM months LEFT JOIN flights f ON substr(f.actual_departure, 1, 7) = substr(months.m, 1, 7)
  AND f.status = 'completed' AND (julianday(f.actual_departure) - julianday(f.scheduled_departure)) * 1440 > 60
GROUP BY months.m ORDER BY month"""),
("H94", ["CTE", "scalar subquery comparison"], "Columns: origin iata_code, completed departures; only airports strictly above the mean completed departures per airport; ordered by count DESC, iata_code.",
 """WITH c AS (
  SELECT ap.iata_code, COUNT(*) AS completed_departures
  FROM flights f JOIN airports ap ON ap.airport_id = f.origin_airport_id
  WHERE f.status = 'completed' GROUP BY ap.airport_id, ap.iata_code
)
SELECT iata_code, completed_departures FROM c
WHERE completed_departures > (SELECT AVG(completed_departures) FROM c)
ORDER BY completed_departures DESC, iata_code"""),
("H95", ["CTE", "NTILE", "date arithmetic"], "Columns: distance quartile (NTILE(4) by distance_km ASC, ties flight_id), completed flights, AVG(distance_km) rounded 0, AVG arrival delay in minutes rounded 1; ordered by quartile.",
 """WITH q AS (
  SELECT f.distance_km, (julianday(f.actual_arrival) - julianday(f.scheduled_arrival)) * 1440 AS arr_delay,
         NTILE(4) OVER (ORDER BY f.distance_km, f.flight_id) AS quartile
  FROM flights f WHERE f.status = 'completed'
)
SELECT quartile, COUNT(*) AS flights, ROUND(AVG(distance_km), 0) AS avg_distance_km,
       ROUND(AVG(arr_delay), 1) AS avg_arrival_delay_min
FROM q GROUP BY quartile ORDER BY quartile"""),
("H96", ["CTE", "running total", "unit conversion"], "Columns: month 'YYYY-MM' of uplift_time, CO2 emissions in tonnes, cumulative CO2 tonnes (both rounded to 1 decimal); ordered by month.",
 """WITH m AS (
  SELECT substr(uplift_time, 1, 7) AS month, SUM(co2_emissions_kg) / 1000.0 AS tonnes
  FROM fuel_uplifts GROUP BY substr(uplift_time, 1, 7)
)
SELECT month, ROUND(tonnes, 1) AS co2_tonnes, ROUND(SUM(tonnes) OVER (ORDER BY month), 1) AS cumulative_tonnes
FROM m ORDER BY month"""),
("H97", ["CTE", "ROW_NUMBER", "GROUP BY"], "Columns: airport region, iata_code, fuel spend USD rounded to 2: per region the single airport with the highest total fuel_uplifts spend (ties: iata_code); ordered by region.",
 """WITH s AS (
  SELECT ap.region, ap.iata_code, SUM(fu.total_cost_usd) AS spend
  FROM fuel_uplifts fu JOIN airports ap ON ap.airport_id = fu.airport_id
  GROUP BY ap.region, ap.airport_id, ap.iata_code
), r AS (
  SELECT s.*, ROW_NUMBER() OVER (PARTITION BY region ORDER BY spend DESC, iata_code) AS rn FROM s
)
SELECT region, iata_code, ROUND(spend, 2) AS fuel_spend_usd FROM r WHERE rn = 1 ORDER BY region"""),
("H98", ["multi-hop join", "arithmetic expression", "date arithmetic"], "Columns: model, completed flights with fuel uplift, average percentage difference between fuel_burned_kg and theoretical burn (fuel_burn_kg_per_hour * actual block hours) rounded to 1 decimal; ordered by model.",
 """SELECT t.model, COUNT(*) AS flights,
       ROUND(AVG(100.0 * (fu.fuel_burned_kg - t.fuel_burn_kg_per_hour * ((julianday(f.actual_arrival) - julianday(f.actual_departure)) * 24))
                 / (t.fuel_burn_kg_per_hour * ((julianday(f.actual_arrival) - julianday(f.actual_departure)) * 24))), 1) AS burn_diff_pct
FROM fuel_uplifts fu JOIN flights f ON f.flight_id = fu.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN aircraft_types t ON t.type_id = a.type_id
WHERE f.status = 'completed' GROUP BY t.type_id, t.model ORDER BY t.model"""),
("H99", ["CTE", "LAG", "AVG"], "Columns: month 'YYYY-MM' of uplift_time, AVG(price_usd_per_litre) for Jet A-1 rounded to 4, month-over-month price change rounded to 4 (NULL for first month); ordered by month.",
 """WITH m AS (
  SELECT substr(uplift_time, 1, 7) AS month, AVG(price_usd_per_litre) AS avg_price
  FROM fuel_uplifts WHERE fuel_type = 'Jet A-1' GROUP BY substr(uplift_time, 1, 7)
)
SELECT month, ROUND(avg_price, 4) AS avg_price_usd_per_l,
       ROUND(avg_price - LAG(avg_price) OVER (ORDER BY month), 4) AS mom_change
FROM m ORDER BY month"""),
("H100", ["multi-hop join", "conditional aggregation"], "Columns: airline name, uplifts, share with SAF > 0 in percent rounded 1, average saf_blend_pct over uplifts with SAF > 0 rounded 2; ordered by airline name.",
 """SELECT al.name AS airline_name, COUNT(*) AS uplifts,
       ROUND(100.0 * SUM(CASE WHEN fu.saf_blend_pct > 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS saf_share_pct,
       ROUND(AVG(CASE WHEN fu.saf_blend_pct > 0 THEN fu.saf_blend_pct END), 2) AS avg_saf_blend_when_used
FROM fuel_uplifts fu JOIN flights f ON f.flight_id = fu.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
JOIN airlines al ON al.airline_id = a.airline_id
GROUP BY al.airline_id, al.name ORDER BY airline_name"""),
("H101", ["CTE", "scalar subquery comparison"], "Columns: airport iata_code, AVG(price_usd_per_litre) rounded to 4: only airports whose average fuel price exceeds the overall average across all uplifts; ordered by avg DESC, iata_code.",
 """WITH p AS (
  SELECT ap.iata_code, AVG(fu.price_usd_per_litre) AS avg_price
  FROM fuel_uplifts fu JOIN airports ap ON ap.airport_id = fu.airport_id
  GROUP BY ap.airport_id, ap.iata_code
)
SELECT iata_code, ROUND(avg_price, 4) AS avg_price_usd_per_l FROM p
WHERE avg_price > (SELECT AVG(price_usd_per_litre) FROM fuel_uplifts)
ORDER BY avg_price_usd_per_l DESC, iata_code"""),
("H102", ["CTE", "ROW_NUMBER", "JOIN"], "Columns: airport region, supplier_name, fuel spend USD rounded to 2: per region the supplier with the highest fuel spend (ties: supplier_name); ordered by region.",
 """WITH s AS (
  SELECT ap.region, fu.supplier_name, SUM(fu.total_cost_usd) AS spend
  FROM fuel_uplifts fu JOIN airports ap ON ap.airport_id = fu.airport_id
  GROUP BY ap.region, fu.supplier_name
), r AS (
  SELECT s.*, ROW_NUMBER() OVER (PARTITION BY region ORDER BY spend DESC, supplier_name) AS rn FROM s
)
SELECT region, supplier_name, ROUND(spend, 2) AS fuel_spend_usd FROM r WHERE rn = 1 ORDER BY region"""),
("H103", ["CTE", "window SUM", "cumulative share"], "Columns: supplier_name, spend USD (rounded 2), share in percent (rounded 1), running cumulative share in percent ordered by spend DESC (rounded 1); ordered by spend DESC, supplier_name.",
 """WITH s AS (
  SELECT supplier_name, SUM(total_cost_usd) AS spend FROM fuel_uplifts GROUP BY supplier_name
)
SELECT supplier_name, ROUND(spend, 2) AS spend_usd,
       ROUND(100.0 * spend / SUM(spend) OVER (), 1) AS share_pct,
       ROUND(100.0 * SUM(spend) OVER (ORDER BY spend DESC, supplier_name) / SUM(spend) OVER (), 1) AS cumulative_share_pct
FROM s ORDER BY spend_usd DESC, supplier_name"""),
("H104", ["CTE", "ROW_NUMBER", "JOIN"], "Columns: airline name, employee_number, first_name, last_name, total_flight_hours: per airline the active crew member with the highest career total_flight_hours (ties: employee_number); ordered by airline name.",
 """WITH r AS (
  SELECT al.name AS airline_name, m.employee_number, m.first_name, m.last_name, m.total_flight_hours,
         ROW_NUMBER() OVER (PARTITION BY al.airline_id ORDER BY m.total_flight_hours DESC, m.employee_number) AS rn
  FROM crew_members m JOIN airlines al ON al.airline_id = m.airline_id WHERE m.is_active = 1
)
SELECT airline_name, employee_number, first_name, last_name, total_flight_hours FROM r WHERE rn = 1 ORDER BY airline_name"""),
("H105", ["multi-hop join", "conditional aggregation", "percentages"], "Columns: crew member's airline name, completed duties with recorded rest, share with rest_minutes_before < 1440 (< 24h) in percent rounded to 1 decimal; ordered DESC.",
 """SELECT al.name AS airline_name, COUNT(*) AS duties,
       ROUND(100.0 * SUM(CASE WHEN ca.rest_minutes_before < 1440 THEN 1 ELSE 0 END) / COUNT(*), 1) AS under_24h_rest_pct
FROM crew_assignments ca JOIN crew_members m ON m.crew_member_id = ca.crew_member_id
JOIN airlines al ON al.airline_id = m.airline_id
WHERE ca.assignment_status = 'completed' AND ca.rest_minutes_before IS NOT NULL
GROUP BY al.airline_id, al.name ORDER BY under_24h_rest_pct DESC, airline_name"""),
("H106", ["CTE", "median", "window functions"], "Columns: duty_role, median block_minutes_credited across completed assignments (SQLite exact median via ROW_NUMBER / COUNT OVER), rounded to 1 decimal; ordered by duty_role.",
 """WITH o AS (
  SELECT duty_role, block_minutes_credited,
         ROW_NUMBER() OVER (PARTITION BY duty_role ORDER BY block_minutes_credited, assignment_id) AS rn,
         COUNT(*) OVER (PARTITION BY duty_role) AS n
  FROM crew_assignments WHERE assignment_status = 'completed'
)
SELECT duty_role, ROUND(AVG(block_minutes_credited), 1) AS median_block_minutes
FROM o WHERE rn IN ((n + 1) / 2, (n + 2) / 2) GROUP BY duty_role ORDER BY duty_role"""),
("H107", ["CTE", "ROW_NUMBER", "multi-hop join"], "Columns: aircraft model, mro_provider, completed work orders: per model the MRO provider with the most completed maintenance records (ties: mro_provider); ordered by model.",
 """WITH c AS (
  SELECT t.model, m.mro_provider, COUNT(*) AS jobs
  FROM maintenance_records m JOIN aircraft a ON a.aircraft_id = m.aircraft_id JOIN aircraft_types t ON t.type_id = a.type_id
  WHERE m.status = 'completed' GROUP BY t.type_id, t.model, m.mro_provider
), r AS (
  SELECT c.*, ROW_NUMBER() OVER (PARTITION BY model ORDER BY jobs DESC, mro_provider) AS rn FROM c
)
SELECT model, mro_provider, jobs FROM r WHERE rn = 1 ORDER BY model"""),
("H108", ["JOIN", "rate per 1000 hours", "LIMIT"], "Columns: tail_number, completed maintenance cost (parts + labor) per 1,000 career flight hours = SUM(parts + labor) / (total_flight_hours / 1000.0) rounded to 2; top 5 aircraft.",
 """SELECT a.tail_number,
       ROUND(SUM(m.parts_cost_usd + m.labor_cost_usd) / (a.total_flight_hours / 1000.0), 2) AS cost_per_1000_fh_usd
FROM maintenance_records m JOIN aircraft a ON a.aircraft_id = m.aircraft_id
WHERE m.status = 'completed' GROUP BY a.aircraft_id, a.tail_number, a.total_flight_hours
ORDER BY cost_per_1000_fh_usd DESC LIMIT 5"""),
("H109", ["CTE", "window SUM", "share of total"], "Columns: check_type, completed jobs, total cost USD (parts + labor, rounded 2), share of all completed maintenance spend in percent (rounded 1); ordered by cost DESC, check_type.",
 """WITH c AS (
  SELECT check_type, COUNT(*) AS jobs, SUM(parts_cost_usd + labor_cost_usd) AS cost
  FROM maintenance_records WHERE status = 'completed' GROUP BY check_type
)
SELECT check_type, jobs, ROUND(cost, 2) AS total_cost_usd,
       ROUND(100.0 * cost / SUM(cost) OVER (), 1) AS cost_share_pct
FROM c ORDER BY total_cost_usd DESC, check_type"""),
("H110", ["CTE x2", "anti-fanout aggregation"], "Columns: airline name, completed maintenance cost USD (rounded 2), total fuel cost USD (rounded 2); pre-aggregated separately per airline; ordered by airline name.",
 """WITH mc AS (
  SELECT a.airline_id, SUM(m.parts_cost_usd + m.labor_cost_usd) AS maint_usd
  FROM maintenance_records m JOIN aircraft a ON a.aircraft_id = m.aircraft_id
  WHERE m.status = 'completed' GROUP BY a.airline_id
), fc AS (
  SELECT a.airline_id, SUM(fu.total_cost_usd) AS fuel_usd
  FROM fuel_uplifts fu JOIN flights f ON f.flight_id = fu.flight_id JOIN aircraft a ON a.aircraft_id = f.aircraft_id
  GROUP BY a.airline_id
)
SELECT al.name AS airline_name, ROUND(mc.maint_usd, 2) AS maint_cost_usd, ROUND(fc.fuel_usd, 2) AS fuel_cost_usd
FROM airlines al JOIN mc ON mc.airline_id = al.airline_id JOIN fc ON fc.airline_id = al.airline_id
ORDER BY airline_name"""),
("H111", ["recursive CTE", "LEFT JOIN", "GROUP BY"], "Columns: every month '2025-01' to '2025-12', number of AOG maintenance records (is_aog = 1) starting that month (0 if none); ordered by month.",
 """WITH RECURSIVE months(m) AS (
  SELECT '2025-01-01' UNION ALL SELECT date(m, '+1 month') FROM months WHERE m < '2025-12-01'
)
SELECT substr(months.m, 1, 7) AS month, COUNT(mrec.maintenance_id) AS aog_events
FROM months LEFT JOIN maintenance_records mrec ON substr(mrec.start_time, 1, 7) = substr(months.m, 1, 7) AND mrec.is_aog = 1
GROUP BY months.m ORDER BY month"""),
("H112", ["JOIN", "conditional aggregation", "percentages"], "Columns: airline name, active pilots (captain or first_officer), number whose license_expiry_date < '2026-06-01', expiring share in percent rounded to 1 decimal; ordered by share DESC, airline name.",
 """SELECT al.name AS airline_name, COUNT(*) AS active_pilots,
       SUM(CASE WHEN m.license_expiry_date < '2026-06-01' THEN 1 ELSE 0 END) AS expiring_soon,
       ROUND(100.0 * SUM(CASE WHEN m.license_expiry_date < '2026-06-01' THEN 1 ELSE 0 END) / COUNT(*), 1) AS expiring_pct
FROM crew_members m JOIN airlines al ON al.airline_id = m.airline_id
WHERE m.is_active = 1 AND m.crew_rank IN ('captain', 'first_officer')
GROUP BY al.airline_id, al.name ORDER BY expiring_pct DESC, airline_name"""),
("H113", ["relational division", "COUNT DISTINCT", "multi-hop join"], "Column: employee_number of crew members who flew as 'captain' on completed flights landing at every cargo hub airport (is_cargo_hub = 1); ordered by employee_number.",
 """SELECT m.employee_number
FROM crew_assignments ca JOIN crew_members m ON m.crew_member_id = ca.crew_member_id
JOIN flights f ON f.flight_id = ca.flight_id JOIN airports ap ON ap.airport_id = f.destination_airport_id
WHERE ca.duty_role = 'captain' AND ca.assignment_status = 'completed' AND ap.is_cargo_hub = 1
GROUP BY m.crew_member_id, m.employee_number
HAVING COUNT(DISTINCT ap.airport_id) = (SELECT COUNT(*) FROM airports WHERE is_cargo_hub = 1)
ORDER BY m.employee_number"""),
("H114", ["CTE", "LAG", "date filtering"], "Columns: month 'YYYY-MM' of start_time in 2025, completed maintenance cost USD (parts + labor, rounded 2), change vs previous month rounded 2 (NULL for first month); ordered by month.",
 """WITH m AS (
  SELECT substr(start_time, 1, 7) AS month, SUM(parts_cost_usd + labor_cost_usd) AS cost
  FROM maintenance_records WHERE status = 'completed' AND start_time >= '2025-01-01' AND start_time < '2026-01-01'
  GROUP BY substr(start_time, 1, 7)
)
SELECT month, ROUND(cost, 2) AS total_cost_usd,
       ROUND(cost - LAG(cost) OVER (ORDER BY month), 2) AS mom_change_usd
FROM m ORDER BY month"""),
("H115", ["CTE", "ROW_NUMBER", "multi-hop join"], "Columns: airline name, employee_number, first_name, last_name, completed block hours rounded to 1 decimal: per crew member's airline the crew member with the most credited block hours on completed assignments (ties: employee_number); ordered by airline name.",
 """WITH b AS (
  SELECT m.airline_id, m.employee_number, m.first_name, m.last_name, SUM(ca.block_minutes_credited) / 60.0 AS hrs
  FROM crew_assignments ca JOIN crew_members m ON m.crew_member_id = ca.crew_member_id
  WHERE ca.assignment_status = 'completed'
  GROUP BY m.crew_member_id, m.airline_id, m.employee_number, m.first_name, m.last_name
), r AS (
  SELECT al.name AS airline_name, b.employee_number, b.first_name, b.last_name, ROUND(b.hrs, 1) AS block_hours,
         ROW_NUMBER() OVER (PARTITION BY b.airline_id ORDER BY b.hrs DESC, b.employee_number) AS rn
  FROM b JOIN airlines al ON al.airline_id = b.airline_id
)
SELECT airline_name, employee_number, first_name, last_name, block_hours FROM r WHERE rn = 1 ORDER BY airline_name"""),
("H116", ["CTE", "anti-fanout aggregation", "COALESCE"], "Columns: loyalty_tier, open invoices (unpaid or partially_paid), remaining open balance USD = SUM(invoice amount - COALESCE(payments, 0)) rounded 2; payments pre-aggregated per invoice; ordered by balance DESC, tier.",
 """WITH p AS (
  SELECT invoice_id, SUM(amount_usd) AS paid FROM payments GROUP BY invoice_id
)
SELECT c.loyalty_tier, COUNT(*) AS open_invoices,
       ROUND(SUM(i.amount_usd - COALESCE(p.paid, 0)), 2) AS open_balance_usd
FROM invoices i LEFT JOIN p ON p.invoice_id = i.invoice_id
JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
WHERE i.status IN ('unpaid', 'partially_paid')
GROUP BY c.loyalty_tier ORDER BY open_balance_usd DESC, c.loyalty_tier"""),
("H117", ["CTE x2", "anti-fanout aggregation", "percentages"], "Columns: sales_region, total invoiced USD (rounded 2), total reconciled payments USD (rounded 2), collection ratio in percent (rounded 1); pre-aggregated per customer; ordered by ratio DESC, sales_region.",
 """WITH inv AS (
  SELECT s.customer_id, SUM(i.amount_usd) AS billed
  FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id GROUP BY s.customer_id
), pay AS (
  SELECT customer_id, SUM(amount_usd) AS paid
  FROM payments WHERE is_reconciled = 1 GROUP BY customer_id
)
SELECT c.sales_region, ROUND(SUM(inv.billed), 2) AS total_invoiced_usd,
       ROUND(SUM(COALESCE(pay.paid, 0)), 2) AS total_reconciled_usd,
       ROUND(100.0 * SUM(COALESCE(pay.paid, 0)) / SUM(inv.billed), 1) AS collection_pct
FROM inv LEFT JOIN pay ON pay.customer_id = inv.customer_id JOIN customers c ON c.customer_id = inv.customer_id
GROUP BY c.sales_region ORDER BY collection_pct DESC, c.sales_region"""),
("H118", ["CTE", "ROW_NUMBER", "cumulative share"], "Columns: customer name, country, invoiced USD rounded 2, cumulative share of total invoiced revenue in percent rounded 1: the top 10 customers by invoiced USD (ties: customer_id); ordered by rank.",
 """WITH r AS (
  SELECT c.customer_id, c.name, c.country, SUM(i.amount_usd) AS rev
  FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
  GROUP BY c.customer_id, c.name, c.country
), k AS (
  SELECT r.*, ROW_NUMBER() OVER (ORDER BY rev DESC, customer_id) AS rn,
         ROUND(100.0 * SUM(rev) OVER (ORDER BY rev DESC, customer_id) / SUM(rev) OVER (), 1) AS cum_share_pct
  FROM r
)
SELECT name, country, ROUND(rev, 2) AS invoiced_usd, cum_share_pct FROM k WHERE rn <= 10 ORDER BY rn"""),
("H119", ["CTE", "median", "window functions"], "Columns: customer_type, median actual shipment weight (total_weight_kg) on delivered shipments, rounded to 1 decimal; ordered by customer_type.",
 """WITH o AS (
  SELECT c.customer_type, s.total_weight_kg,
         ROW_NUMBER() OVER (PARTITION BY c.customer_type ORDER BY s.total_weight_kg, s.shipment_id) AS rn,
         COUNT(*) OVER (PARTITION BY c.customer_type) AS n
  FROM shipments s JOIN customers c ON c.customer_id = s.customer_id WHERE s.status = 'delivered'
)
SELECT customer_type, ROUND(AVG(total_weight_kg), 1) AS median_weight_kg
FROM o WHERE rn IN ((n + 1) / 2, (n + 2) / 2) GROUP BY customer_type ORDER BY customer_type"""),
("H120", ["CTE x2", "CROSS JOIN", "percentages"], "Columns: commodity_category, percent of delivered shipments that are volumetrically rated (chargeable > total weight) rounded 1, percentage-point difference vs the overall delivered volumetric rate rounded 1; ordered by share DESC, category.",
 """WITH v AS (
  SELECT commodity_category, COUNT(*) AS delivered,
         100.0 * SUM(CASE WHEN chargeable_weight_kg > total_weight_kg THEN 1 ELSE 0 END) / COUNT(*) AS vol_pct
  FROM shipments WHERE status = 'delivered' GROUP BY commodity_category
), ov AS (
  SELECT 100.0 * SUM(CASE WHEN chargeable_weight_kg > total_weight_kg THEN 1 ELSE 0 END) / COUNT(*) AS all_pct
  FROM shipments WHERE status = 'delivered'
)
SELECT v.commodity_category, ROUND(v.vol_pct, 1) AS volumetric_pct,
       ROUND(v.vol_pct - ov.all_pct, 1) AS diff_from_overall_pp
FROM v CROSS JOIN ov ORDER BY volumetric_pct DESC, v.commodity_category"""),
("H121", ["self-join on legs", "multi-hop join", "GROUP BY"], "Columns: leg 1 aircraft model, leg 2 aircraft model, number of two-leg flown shipments where leg 1 and leg 2 used different aircraft types (gauge change); ordered by count DESC, leg 1 model, leg 2 model.",
 """SELECT t1.model AS leg1_model, t2.model AS leg2_model, COUNT(*) AS gauge_change_shipments
FROM flight_cargo l1 JOIN flight_cargo l2 ON l2.shipment_id = l1.shipment_id AND l2.leg_number = 2
JOIN flights f1 ON f1.flight_id = l1.flight_id JOIN aircraft a1 ON a1.aircraft_id = f1.aircraft_id JOIN aircraft_types t1 ON t1.type_id = a1.type_id
JOIN flights f2 ON f2.flight_id = l2.flight_id JOIN aircraft a2 ON a2.aircraft_id = f2.aircraft_id JOIN aircraft_types t2 ON t2.type_id = a2.type_id
WHERE l1.leg_number = 1 AND l1.leg_status = 'flown' AND l2.leg_status = 'flown' AND t1.type_id <> t2.type_id
GROUP BY t1.model, t2.model ORDER BY gauge_change_shipments DESC, leg1_model, leg2_model"""),
("H122", ["self-join on legs", "date arithmetic", "AVG"], "Columns: connecting airport iata_code, two-leg flown shipments connecting there (leg 1 destination = leg 2 origin), average layover hours (leg 2 actual departure - leg 1 actual arrival) rounded 1; ordered by count DESC, iata_code.",
 """SELECT ap.iata_code, COUNT(*) AS connecting_shipments,
       ROUND(AVG((julianday(f2.actual_departure) - julianday(f1.actual_arrival)) * 24), 1) AS avg_layover_hours
FROM flight_cargo l1 JOIN flight_cargo l2 ON l2.shipment_id = l1.shipment_id AND l2.leg_number = 2
JOIN flights f1 ON f1.flight_id = l1.flight_id JOIN flights f2 ON f2.flight_id = l2.flight_id
JOIN airports ap ON ap.airport_id = f1.destination_airport_id
WHERE l1.leg_number = 1 AND l1.leg_status = 'flown' AND l2.leg_status = 'flown' AND f1.destination_airport_id = f2.origin_airport_id
GROUP BY ap.airport_id, ap.iata_code ORDER BY connecting_shipments DESC, ap.iata_code"""),
("H123", ["relational division", "COUNT DISTINCT", "subquery"], "Columns: customer name, country of customers with non-cancelled shipments across all commodity categories; ordered by name, country.",
 """SELECT c.name, c.country
FROM shipments s JOIN customers c ON c.customer_id = s.customer_id
WHERE s.status <> 'cancelled'
GROUP BY c.customer_id, c.name, c.country
HAVING COUNT(DISTINCT s.commodity_category) = (SELECT COUNT(DISTINCT commodity_category) FROM shipments)
ORDER BY c.name, c.country"""),
("H124", ["relational division", "COUNT DISTINCT", "JOIN"], "Columns: customer name, country of customers whose non-cancelled shipments originated from every airport region; ordered by name, country.",
 """SELECT c.name, c.country
FROM shipments s JOIN customers c ON c.customer_id = s.customer_id
JOIN airports ap ON ap.airport_id = s.origin_airport_id
WHERE s.status <> 'cancelled'
GROUP BY c.customer_id, c.name, c.country
HAVING COUNT(DISTINCT ap.region) = (SELECT COUNT(DISTINCT region) FROM airports)
ORDER BY c.name, c.country"""),
("H125", ["CTE", "LEFT JOIN", "percentages"], "Columns: airline name, completed flights, completed flights with zero flight_cargo rows (empty), empty-flight share in percent rounded 1; ordered by share DESC, airline name.",
 """WITH fc_cnt AS (
  SELECT flight_id, COUNT(*) AS legs FROM flight_cargo GROUP BY flight_id
)
SELECT al.name AS airline_name, COUNT(*) AS completed_flights,
       SUM(CASE WHEN fc_cnt.flight_id IS NULL THEN 1 ELSE 0 END) AS empty_flights,
       ROUND(100.0 * SUM(CASE WHEN fc_cnt.flight_id IS NULL THEN 1 ELSE 0 END) / COUNT(*), 1) AS empty_pct
FROM flights f LEFT JOIN fc_cnt ON fc_cnt.flight_id = f.flight_id
JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
WHERE f.status = 'completed' GROUP BY al.airline_id, al.name ORDER BY empty_pct DESC, airline_name"""),
("H126", ["CTE", "HAVING", "multi-hop join"], "Columns: loyalty_tier, number of invoices settled across 2 or more separate payment rows; ordered by count DESC, loyalty_tier.",
 """WITH mp AS (
  SELECT invoice_id, COUNT(*) AS pay_cnt FROM payments GROUP BY invoice_id HAVING COUNT(*) >= 2
)
SELECT c.loyalty_tier, COUNT(*) AS split_paid_invoices
FROM mp JOIN invoices i ON i.invoice_id = mp.invoice_id
JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
GROUP BY c.loyalty_tier ORDER BY split_paid_invoices DESC, c.loyalty_tier"""),
("H127", ["CTE", "anti-fanout MAX", "date arithmetic"], "Columns: loyalty_tier, paid invoices, average days between due_date and final payment_date (MAX per invoice; positive = late) rounded to 1 decimal; ordered by loyalty_tier.",
 """WITH lp AS (
  SELECT invoice_id, MAX(payment_date) AS final_pay_date FROM payments GROUP BY invoice_id
)
SELECT c.loyalty_tier, COUNT(*) AS paid_invoices,
       ROUND(AVG(julianday(lp.final_pay_date) - julianday(i.due_date)), 1) AS avg_days_vs_due
FROM invoices i JOIN lp ON lp.invoice_id = i.invoice_id
JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
WHERE i.status = 'paid' GROUP BY c.loyalty_tier ORDER BY c.loyalty_tier"""),
("H128", ["CTE", "window AVG", "comparison"], "Columns: customer name, sales_region, customer avg shipment weight kg, sales-region mean of customer averages (both rounded 1): customers strictly above their region average; ordered by sales_region, name.",
 """WITH ca AS (
  SELECT c.customer_id, c.name, c.sales_region, AVG(s.total_weight_kg) AS cust_avg
  FROM shipments s JOIN customers c ON c.customer_id = s.customer_id
  WHERE s.status <> 'cancelled' GROUP BY c.customer_id, c.name, c.sales_region
), ra AS (
  SELECT ca.*, AVG(cust_avg) OVER (PARTITION BY sales_region) AS region_avg FROM ca
)
SELECT name, sales_region, ROUND(cust_avg, 1) AS customer_avg_kg, ROUND(region_avg, 1) AS region_avg_kg
FROM ra WHERE cust_avg > region_avg ORDER BY sales_region, name"""),
("H129", ["CTE", "moving average", "ROWS BETWEEN"], "Columns: month 'YYYY-MM' of booking_date in 2025, booked weight in tonnes (non-cancelled), 3-month rolling average tonnes (current + 2 preceding rows), both rounded to 1; ordered by month.",
 """WITH m AS (
  SELECT substr(booking_date, 1, 7) AS month, SUM(total_weight_kg) / 1000.0 AS tonnes
  FROM shipments WHERE status <> 'cancelled' AND booking_date >= '2025-01-01' AND booking_date < '2026-01-01'
  GROUP BY substr(booking_date, 1, 7)
)
SELECT month, ROUND(tonnes, 1) AS booked_tonnes,
       ROUND(AVG(tonnes) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1) AS rolling_3m_tonnes
FROM m ORDER BY month"""),
("H130", ["CTE", "ROW_NUMBER", "top N per group"], "Columns: service_level, origin IATA, destination IATA, delivered shipments: each service level's top 3 directed lanes (ties: origin, destination); ordered by service_level, count DESC, origin, destination.",
 """WITH l AS (
  SELECT s.service_level, o.iata_code AS origin, d.iata_code AS destination, COUNT(*) AS shipments
  FROM shipments s JOIN airports o ON o.airport_id = s.origin_airport_id JOIN airports d ON d.airport_id = s.destination_airport_id
  WHERE s.status = 'delivered' GROUP BY s.service_level, o.iata_code, d.iata_code
), r AS (
  SELECT l.*, ROW_NUMBER() OVER (PARTITION BY service_level ORDER BY shipments DESC, origin, destination) AS rn FROM l
)
SELECT service_level, origin, destination, shipments FROM r WHERE rn <= 3
ORDER BY service_level, shipments DESC, origin, destination"""),
("H131", ["CTE", "anti-fanout aggregation", "LEFT JOIN"], "Columns: customer_type, partially paid invoices, remaining unpaid balance USD = SUM(invoice amount - COALESCE(payments, 0)) rounded 2; ordered by balance DESC, customer_type.",
 """WITH pay AS (
  SELECT invoice_id, SUM(amount_usd) AS paid_usd FROM payments GROUP BY invoice_id
)
SELECT c.customer_type, COUNT(*) AS partial_invoices,
       ROUND(SUM(i.amount_usd - COALESCE(pay.paid_usd, 0)), 2) AS remaining_usd
FROM invoices i LEFT JOIN pay ON pay.invoice_id = i.invoice_id
JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
WHERE i.status = 'partially_paid' GROUP BY c.customer_type ORDER BY remaining_usd DESC, c.customer_type"""),
("H132", ["CTE", "conditional aggregation", "cohort growth"], "Columns: customer name, country, H1 2025 invoiced USD, H2 2025 invoiced USD (rounded 2), H2 growth vs H1 in percent (rounded 1): customers with H1 > 0 and at least +25% growth; ordered by growth DESC, name, country.",
 """WITH h AS (
  SELECT c.customer_id, c.name, c.country,
         SUM(CASE WHEN i.issued_date >= '2025-01-01' AND i.issued_date < '2025-07-01' THEN i.amount_usd ELSE 0 END) AS h1_usd,
         SUM(CASE WHEN i.issued_date >= '2025-07-01' AND i.issued_date < '2026-01-01' THEN i.amount_usd ELSE 0 END) AS h2_usd
  FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
  GROUP BY c.customer_id, c.name, c.country
)
SELECT name, country, ROUND(h1_usd, 2) AS h1_usd, ROUND(h2_usd, 2) AS h2_usd,
       ROUND(100.0 * (h2_usd - h1_usd) / h1_usd, 1) AS growth_pct
FROM h WHERE h1_usd > 0 AND h2_usd >= 1.25 * h1_usd ORDER BY growth_pct DESC, name, country"""),
("H133", ["CTE", "RANK", "percentages"], "Columns: non-USD original_currency, payments, total USD (rounded 2), bank charges USD (rounded 2), fee share in percent (rounded 2), RANK() by fee share DESC; ordered by rank, currency.",
 """WITH f AS (
  SELECT original_currency, COUNT(*) AS payments, SUM(amount_usd) AS total_usd, SUM(bank_charges_usd) AS charges_usd
  FROM payments WHERE original_currency <> 'USD' GROUP BY original_currency
)
SELECT original_currency, payments, ROUND(total_usd, 2) AS total_usd, ROUND(charges_usd, 2) AS charges_usd,
       ROUND(100.0 * charges_usd / total_usd, 2) AS fee_pct, RANK() OVER (ORDER BY charges_usd / total_usd DESC) AS fee_rank
FROM f ORDER BY fee_rank, original_currency"""),
("H134", ["JOIN", "date comparison", "percentages"], "Columns: service_level, shipments with a DLV scan, late deliveries (DLV date > requested_delivery_date), on-time rate in percent rounded 1; ordered by service_level.",
 """SELECT s.service_level, COUNT(*) AS dlv_shipments,
       SUM(CASE WHEN substr(te.event_time, 1, 10) > s.requested_delivery_date THEN 1 ELSE 0 END) AS late_deliveries,
       ROUND(100.0 * SUM(CASE WHEN substr(te.event_time, 1, 10) <= s.requested_delivery_date THEN 1 ELSE 0 END) / COUNT(*), 1) AS on_time_pct
FROM shipments s JOIN tracking_events te ON te.shipment_id = s.shipment_id AND te.event_code = 'DLV'
GROUP BY s.service_level ORDER BY s.service_level"""),
("H135", ["CTE x2", "anti-fanout aggregation"], "Columns: commodity_category, total invoiced USD (rounded 2), total paid insurance claims USD (rounded 2); pre-aggregated separately before joining; ordered by invoiced DESC.",
 """WITH rev AS (
  SELECT s.commodity_category, SUM(i.amount_usd) AS invoiced_usd
  FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id GROUP BY s.commodity_category
), clm AS (
  SELECT s.commodity_category, SUM(ic.approved_amount_usd) AS paid_claims_usd
  FROM insurance_claims ic JOIN incidents inc ON inc.incident_id = ic.incident_id
  JOIN flight_cargo fc ON fc.flight_cargo_id = inc.flight_cargo_id JOIN shipments s ON s.shipment_id = fc.shipment_id
  WHERE ic.status = 'paid' GROUP BY s.commodity_category
)
SELECT rev.commodity_category, ROUND(rev.invoiced_usd, 2) AS invoiced_usd,
       ROUND(COALESCE(clm.paid_claims_usd, 0), 2) AS paid_claims_usd
FROM rev LEFT JOIN clm ON clm.commodity_category = rev.commodity_category ORDER BY rev.invoiced_usd DESC"""),
("H136", ["CTE", "ROW_NUMBER", "JOIN"], "Columns: customer_type, customer name, reconciled payments USD rounded to 2: per customer type the account with the most reconciled cash received (ties: customer_id); ordered by customer_type.",
 """WITH p AS (
  SELECT c.customer_id, c.customer_type, c.name, SUM(pm.amount_usd) AS paid
  FROM payments pm JOIN customers c ON c.customer_id = pm.customer_id
  WHERE pm.is_reconciled = 1 GROUP BY c.customer_id, c.customer_type, c.name
), r AS (
  SELECT p.*, ROW_NUMBER() OVER (PARTITION BY customer_type ORDER BY paid DESC, customer_id) AS rn FROM p
)
SELECT customer_type, name, ROUND(paid, 2) AS reconciled_usd FROM r WHERE rn = 1 ORDER BY customer_type"""),
("H137", ["CTE", "NTILE partitioned", "AVG"], "Columns: commodity_category, value quartile (NTILE(4) within commodity by declared_value_usd ASC, ties shipment_id), non-cancelled shipments, AVG(declared_value_usd) rounded 2; ordered by commodity, quartile.",
 """WITH q AS (
  SELECT commodity_category, declared_value_usd,
         NTILE(4) OVER (PARTITION BY commodity_category ORDER BY declared_value_usd, shipment_id) AS quartile
  FROM shipments WHERE status <> 'cancelled'
)
SELECT commodity_category, quartile, COUNT(*) AS shipments, ROUND(AVG(declared_value_usd), 2) AS avg_declared_usd
FROM q GROUP BY commodity_category, quartile ORDER BY commodity_category, quartile"""),
("H138", ["CTE", "HAVING COUNT DISTINCT", "multi-hop join"], "Columns: airline name, completed flights carrying both 'electronics' and 'pharmaceuticals' shipments on the same flight; ordered by count DESC, airline name.",
 """WITH mf AS (
  SELECT fc.flight_id
  FROM flight_cargo fc JOIN shipments s ON s.shipment_id = fc.shipment_id
  WHERE s.commodity_category IN ('electronics', 'pharmaceuticals')
  GROUP BY fc.flight_id HAVING COUNT(DISTINCT s.commodity_category) = 2
)
SELECT al.name AS airline_name, COUNT(*) AS mixed_flights
FROM mf JOIN flights f ON f.flight_id = mf.flight_id
JOIN aircraft a ON a.aircraft_id = f.aircraft_id JOIN airlines al ON al.airline_id = a.airline_id
WHERE f.status = 'completed' GROUP BY al.airline_id, al.name ORDER BY mixed_flights DESC, airline_name"""),
("H139", ["multi-hop join", "arithmetic expression", "AVG"], "Columns: loyalty_tier, average surcharge+fee share of pre-discount invoice bill = AVG(100 * (fuel + security + handling + dg) / (amount + discount)) rounded to 2 decimals; ordered by loyalty_tier.",
 """SELECT c.loyalty_tier,
       ROUND(AVG(100.0 * (i.fuel_surcharge_usd + i.security_fee_usd + i.handling_fee_usd + i.dg_surcharge_usd)
                 / (i.amount_usd + i.discount_usd)), 2) AS avg_surcharge_share_pct
FROM invoices i JOIN shipments s ON s.shipment_id = i.shipment_id JOIN customers c ON c.customer_id = s.customer_id
GROUP BY c.loyalty_tier ORDER BY c.loyalty_tier"""),
("H140", ["CTE", "LAG", "date arithmetic"], "Columns: customer_type, follow-up instalment payments (where a previous payment exists on the same invoice), average days since the previous payment rounded to 1 decimal; ordered by days DESC, customer_type.",
 """WITH p AS (
  SELECT pm.invoice_id, pm.customer_id, pm.payment_date,
         LAG(pm.payment_date) OVER (PARTITION BY pm.invoice_id ORDER BY pm.payment_date, pm.payment_id) AS prev_date
  FROM payments pm
)
SELECT c.customer_type, COUNT(*) AS follow_up_payments,
       ROUND(AVG(julianday(p.payment_date) - julianday(p.prev_date)), 1) AS avg_days_between_payments
FROM p JOIN customers c ON c.customer_id = p.customer_id
WHERE p.prev_date IS NOT NULL GROUP BY c.customer_type ORDER BY avg_days_between_payments DESC, c.customer_type"""),
("H141", ["recursive CTE", "running total", "COALESCE"], "Columns: every month '2025-01' to '2025-12', reconciled payments USD collected that month (0 if none), cumulative USD collected, both rounded to 2 decimals; ordered by month.",
 """WITH RECURSIVE months(m) AS (
  SELECT '2025-01-01' UNION ALL SELECT date(m, '+1 month') FROM months WHERE m < '2025-12-01'
), col AS (
  SELECT substr(months.m, 1, 7) AS month, COALESCE(SUM(pm.amount_usd), 0) AS collected_usd
  FROM months LEFT JOIN payments pm ON substr(pm.payment_date, 1, 7) = substr(months.m, 1, 7) AND pm.is_reconciled = 1
  GROUP BY months.m
)
SELECT month, ROUND(collected_usd, 2) AS collected_usd,
       ROUND(SUM(collected_usd) OVER (ORDER BY month), 2) AS cumulative_usd
FROM col ORDER BY month"""),
("H142", ["CTE", "anti-fanout MAX", "percentages"], "Columns: origin airport region, paid invoices, paid on or before due_date (MAX payment_date <= due_date), on-time paid share in percent rounded 1; ordered by share DESC, region.",
 """WITH lp AS (
  SELECT invoice_id, MAX(payment_date) AS final_pay FROM payments GROUP BY invoice_id
)
SELECT ap.region, COUNT(*) AS paid_shipments,
       SUM(CASE WHEN lp.final_pay <= i.due_date THEN 1 ELSE 0 END) AS paid_on_time,
       ROUND(100.0 * SUM(CASE WHEN lp.final_pay <= i.due_date THEN 1 ELSE 0 END) / COUNT(*), 1) AS on_time_paid_pct
FROM invoices i JOIN lp ON lp.invoice_id = i.invoice_id
JOIN shipments s ON s.shipment_id = i.shipment_id JOIN airports ap ON ap.airport_id = s.origin_airport_id
WHERE i.status = 'paid' GROUP BY ap.region ORDER BY on_time_paid_pct DESC, ap.region"""),
("H143", ["CTE x2", "anti-fanout rate"], "Columns: commodity_category, flown cargo legs, incidents on flown legs, incident rate per 100 flown legs rounded to 2 decimals; pre-aggregated separately; ordered by rate DESC, category.",
 """WITH legs AS (
  SELECT s.commodity_category, COUNT(*) AS flown_legs
  FROM flight_cargo fc JOIN shipments s ON s.shipment_id = fc.shipment_id
  WHERE fc.leg_status = 'flown' GROUP BY s.commodity_category
), incs AS (
  SELECT s.commodity_category, COUNT(*) AS incidents
  FROM incidents inc JOIN flight_cargo fc ON fc.flight_cargo_id = inc.flight_cargo_id
  JOIN shipments s ON s.shipment_id = fc.shipment_id
  WHERE fc.leg_status = 'flown' GROUP BY s.commodity_category
)
SELECT legs.commodity_category, legs.flown_legs, COALESCE(incs.incidents, 0) AS incidents,
       ROUND(100.0 * COALESCE(incs.incidents, 0) / legs.flown_legs, 2) AS incidents_per_100_legs
FROM legs LEFT JOIN incs ON incs.commodity_category = legs.commodity_category
ORDER BY incidents_per_100_legs DESC, legs.commodity_category"""),
("H144", ["self-join", "customs", "percentages"], "Columns: import customs_country, shipments having both a cleared export declaration and an import declaration, held import count, held rate in percent rounded 1; ordered by held rate DESC, country.",
 """SELECT imp.customs_country, COUNT(*) AS shipments_with_cleared_export,
       SUM(CASE WHEN imp.status = 'held' THEN 1 ELSE 0 END) AS held_imports,
       ROUND(100.0 * SUM(CASE WHEN imp.status = 'held' THEN 1 ELSE 0 END) / COUNT(*), 1) AS held_pct
FROM customs_declarations exp_cd
JOIN customs_declarations imp ON imp.shipment_id = exp_cd.shipment_id AND imp.declaration_type = 'import'
WHERE exp_cd.declaration_type = 'export' AND exp_cd.status = 'cleared'
GROUP BY imp.customs_country ORDER BY held_pct DESC, imp.customs_country"""),
("H145", ["CTE", "conditional MIN", "date arithmetic"], "Columns: loyalty_tier, shipments with both RCS and DLV scans, average hours from first RCS to first DLV rounded to 1 decimal; ordered by loyalty_tier.",
 """WITH t AS (
  SELECT shipment_id,
         MIN(CASE WHEN event_code = 'RCS' THEN event_time END) AS rcs_time,
         MIN(CASE WHEN event_code = 'DLV' THEN event_time END) AS dlv_time
  FROM tracking_events GROUP BY shipment_id
)
SELECT c.loyalty_tier, COUNT(*) AS shipments,
       ROUND(AVG((julianday(t.dlv_time) - julianday(t.rcs_time)) * 24), 1) AS avg_transit_hours
FROM t JOIN shipments s ON s.shipment_id = t.shipment_id JOIN customers c ON c.customer_id = s.customer_id
WHERE t.rcs_time IS NOT NULL AND t.dlv_time IS NOT NULL GROUP BY c.loyalty_tier ORDER BY c.loyalty_tier"""),
("H146", ["JOIN", "COUNT DISTINCT", "range check"], "Columns: commodity_category, number of distinct temperature-controlled shipments that recorded at least one tracking temperature_c outside [min_temperature_c, max_temperature_c]; ordered by count DESC, category.",
 """SELECT s.commodity_category, COUNT(DISTINCT s.shipment_id) AS excursion_shipments
FROM tracking_events te JOIN shipments s ON s.shipment_id = te.shipment_id
WHERE s.is_temperature_controlled = 1 AND te.temperature_c IS NOT NULL
  AND (te.temperature_c < s.min_temperature_c OR te.temperature_c > s.max_temperature_c)
GROUP BY s.commodity_category ORDER BY excursion_shipments DESC, s.commodity_category"""),
("H147", ["CTE", "RANK", "percentages"], "Columns: insurer_name, accepted (approved or paid) claims with claimed > 0, average payout ratio (approved / claimed * 100) rounded 1, RANK() by ratio DESC; ordered by rank, insurer_name.",
 """WITH r AS (
  SELECT insurer_name, COUNT(*) AS accepted_claims,
         AVG(100.0 * approved_amount_usd / claimed_amount_usd) AS payout_ratio_pct
  FROM insurance_claims WHERE status IN ('approved', 'paid') AND claimed_amount_usd > 0
  GROUP BY insurer_name
)
SELECT insurer_name, accepted_claims, ROUND(payout_ratio_pct, 1) AS payout_ratio_pct,
       RANK() OVER (ORDER BY payout_ratio_pct DESC) AS insurer_rank
FROM r ORDER BY insurer_rank, insurer_name"""),
("H148", ["self-join", "date arithmetic", "AVG"], "Columns: warehouse_type, RCF-to-NFD scan pairs at the same warehouse, average hours from RCF to NFD rounded to 2 decimals; ordered by hours DESC, warehouse_type.",
 """SELECT w.warehouse_type, COUNT(*) AS handovers,
       ROUND(AVG((julianday(n.event_time) - julianday(r.event_time)) * 24), 2) AS avg_rcf_to_nfd_hours
FROM tracking_events r
JOIN tracking_events n ON n.shipment_id = r.shipment_id AND n.warehouse_id = r.warehouse_id AND n.event_code = 'NFD'
JOIN warehouses w ON w.warehouse_id = r.warehouse_id
WHERE r.event_code = 'RCF' GROUP BY w.warehouse_type ORDER BY avg_rcf_to_nfd_hours DESC, w.warehouse_type"""),
("H149", ["CTE x2", "date arithmetic", "HAVING"], "Columns: airport iata_code, shipment ARR-to-RCF pairs at that airport, average hours from first ARR to first RCF rounded to 2 decimals; airports with at least 50 pairs; ordered by hours DESC, iata_code.",
 """WITH arr AS (
  SELECT shipment_id, airport_id, MIN(event_time) AS arr_time
  FROM tracking_events WHERE event_code = 'ARR' GROUP BY shipment_id, airport_id
), rcf AS (
  SELECT shipment_id, airport_id, MIN(event_time) AS rcf_time
  FROM tracking_events WHERE event_code = 'RCF' GROUP BY shipment_id, airport_id
)
SELECT ap.iata_code, COUNT(*) AS transfers,
       ROUND(AVG((julianday(rcf.rcf_time) - julianday(arr.arr_time)) * 24), 2) AS avg_transfer_hours
FROM arr JOIN rcf ON rcf.shipment_id = arr.shipment_id AND rcf.airport_id = arr.airport_id
JOIN airports ap ON ap.airport_id = arr.airport_id
GROUP BY ap.airport_id, ap.iata_code HAVING COUNT(*) >= 50
ORDER BY avg_transfer_hours DESC, ap.iata_code"""),
("H150", ["CTE", "LEFT JOIN", "percentages"], "Columns: service_level, non-cancelled shipments, multi-leg shipments (max leg_number >= 2), connecting share in percent rounded 1; ordered by share DESC, service_level.",
 """WITH ml AS (
  SELECT s.shipment_id, s.service_level, COALESCE(MAX(fc.leg_number), 0) AS max_leg
  FROM shipments s LEFT JOIN flight_cargo fc ON fc.shipment_id = s.shipment_id
  WHERE s.status <> 'cancelled' GROUP BY s.shipment_id, s.service_level
)
SELECT service_level, COUNT(*) AS shipments,
       SUM(CASE WHEN max_leg >= 2 THEN 1 ELSE 0 END) AS connecting_shipments,
       ROUND(100.0 * SUM(CASE WHEN max_leg >= 2 THEN 1 ELSE 0 END) / COUNT(*), 1) AS connecting_pct
FROM ml GROUP BY service_level ORDER BY connecting_pct DESC, service_level"""),
("H151", ["multi-hop join", "SUM", "percentages"], "Columns: commodity_category, sum of incident estimated claims USD, sum of paid insurance payouts USD (both rounded 2), recovery ratio (paid / estimate * 100) rounded 1 for paid claims with estimate > 0; ordered by recovery DESC, category.",
 """SELECT s.commodity_category, ROUND(SUM(inc.claim_amount_usd), 2) AS incident_estimate_usd,
       ROUND(SUM(ic.approved_amount_usd), 2) AS paid_claim_usd,
       ROUND(100.0 * SUM(ic.approved_amount_usd) / SUM(inc.claim_amount_usd), 1) AS recovery_pct
FROM insurance_claims ic JOIN incidents inc ON inc.incident_id = ic.incident_id
JOIN flight_cargo fc ON fc.flight_cargo_id = inc.flight_cargo_id JOIN shipments s ON s.shipment_id = fc.shipment_id
WHERE ic.status = 'paid' AND inc.claim_amount_usd > 0
GROUP BY s.commodity_category ORDER BY recovery_pct DESC, s.commodity_category"""),
("H152", ["conditional aggregation", "percentages", "GROUP BY"], "Columns: broker_name, total declarations, inspected count, discrepancy count, discrepancy rate in percent (discrepancies / all * 100) rounded 2; ordered by rate DESC, broker_name.",
 """SELECT broker_name, COUNT(*) AS declarations,
       SUM(CASE WHEN inspection_required = 1 THEN 1 ELSE 0 END) AS inspected,
       SUM(CASE WHEN inspection_result = 'discrepancy' THEN 1 ELSE 0 END) AS discrepancies,
       ROUND(100.0 * SUM(CASE WHEN inspection_result = 'discrepancy' THEN 1 ELSE 0 END) / COUNT(*), 2) AS discrepancy_pct
FROM customs_declarations GROUP BY broker_name ORDER BY discrepancy_pct DESC, broker_name"""),
("H153", ["CTE x2", "anti-fanout aggregation", "rate"], "Columns: warehouse_type, RCS acceptance scans, warehouse-linked incidents, incident rate per 100 RCS scans rounded 2; pre-aggregated per warehouse; ordered by rate DESC, warehouse_type.",
 """WITH scans AS (
  SELECT warehouse_id, COUNT(*) AS rcs_cnt FROM tracking_events WHERE event_code = 'RCS' GROUP BY warehouse_id
), incs AS (
  SELECT warehouse_id, COUNT(*) AS inc_cnt FROM incidents WHERE warehouse_id IS NOT NULL GROUP BY warehouse_id
)
SELECT w.warehouse_type, SUM(COALESCE(scans.rcs_cnt, 0)) AS rcs_scans,
       SUM(COALESCE(incs.inc_cnt, 0)) AS warehouse_incidents,
       ROUND(100.0 * SUM(COALESCE(incs.inc_cnt, 0)) / SUM(scans.rcs_cnt), 2) AS incidents_per_100_rcs
FROM warehouses w LEFT JOIN scans ON scans.warehouse_id = w.warehouse_id LEFT JOIN incs ON incs.warehouse_id = w.warehouse_id
GROUP BY w.warehouse_type ORDER BY incidents_per_100_rcs DESC, w.warehouse_type"""),
("H154", ["recursive CTE", "LEFT JOIN", "date arithmetic"], "Columns: every month '2025-01' to '2025-12', cleared import declarations submitted that month, average clearance hours (cleared_at - submitted_at) rounded 2; ordered by month.",
 """WITH RECURSIVE months(m) AS (
  SELECT '2025-01-01' UNION ALL SELECT date(m, '+1 month') FROM months WHERE m < '2025-12-01'
)
SELECT substr(months.m, 1, 7) AS month, COUNT(cd.declaration_id) AS cleared_imports,
       ROUND(AVG((julianday(cd.cleared_at) - julianday(cd.submitted_at)) * 24), 2) AS avg_clearance_hours
FROM months LEFT JOIN customs_declarations cd ON substr(cd.submitted_at, 1, 7) = substr(months.m, 1, 7)
  AND cd.declaration_type = 'import' AND cd.status = 'cleared'
GROUP BY months.m ORDER BY month"""),
("H155", ["CTE", "NTILE", "date arithmetic"], "Columns: settlement-speed quartile (NTILE(4) by settlement_date - filed_date ASC for paid claims, ties claim_id), claims, AVG(claimed_amount_usd) rounded 2, AVG days to settle rounded 1; ordered by quartile.",
 """WITH q AS (
  SELECT claimed_amount_usd, julianday(settlement_date) - julianday(filed_date) AS settle_days,
         NTILE(4) OVER (ORDER BY julianday(settlement_date) - julianday(filed_date), claim_id) AS quartile
  FROM insurance_claims WHERE status = 'paid'
)
SELECT quartile, COUNT(*) AS claims, ROUND(AVG(claimed_amount_usd), 2) AS avg_claimed_usd,
       ROUND(AVG(settle_days), 1) AS avg_days_to_settle
FROM q GROUP BY quartile ORDER BY quartile"""),
("H156", ["CTE", "EXISTS", "CASE grouping"], "Columns: incident_group ('with_incident' if at least one flight_cargo incident exists on the flight else 'no_incident'), completed flights, AVG departure delay in minutes rounded 1; ordered by group.",
 """WITH g AS (
  SELECT CASE WHEN EXISTS (SELECT 1 FROM flight_cargo fc JOIN incidents i ON i.flight_cargo_id = fc.flight_cargo_id
                           WHERE fc.flight_id = f.flight_id)
              THEN 'with_incident' ELSE 'no_incident' END AS incident_group,
         (julianday(f.actual_departure) - julianday(f.scheduled_departure)) * 1440 AS dep_delay
  FROM flights f WHERE f.status = 'completed'
)
SELECT incident_group, COUNT(*) AS completed_flights, ROUND(AVG(dep_delay), 1) AS avg_departure_delay_min
FROM g GROUP BY incident_group ORDER BY incident_group"""),
("H157", ["JOIN x2", "ABS", "AVG"], "Columns: warehouse operator_name, RCS scans, mean absolute difference between scale weight_kg and booked total_weight_kg (ABS) rounded 2; ordered by diff DESC, operator_name.",
 """SELECT w.operator_name, COUNT(*) AS rcs_scans,
       ROUND(AVG(ABS(te.weight_kg - s.total_weight_kg)), 2) AS mean_abs_weight_diff_kg
FROM tracking_events te JOIN warehouses w ON w.warehouse_id = te.warehouse_id
JOIN shipments s ON s.shipment_id = te.shipment_id
WHERE te.event_code = 'RCS' GROUP BY w.operator_name ORDER BY mean_abs_weight_diff_kg DESC, w.operator_name"""),
("H158", ["CTE", "ROW_NUMBER", "GROUP BY"], "Columns: customs_country, broker_name, cleared import customs_value_usd rounded 2: per country the broker with the highest cleared import customs value (ties: broker_name); ordered by customs_country.",
 """WITH b AS (
  SELECT customs_country, broker_name, SUM(customs_value_usd) AS import_val
  FROM customs_declarations WHERE declaration_type = 'import' AND status = 'cleared'
  GROUP BY customs_country, broker_name
), r AS (
  SELECT b.*, ROW_NUMBER() OVER (PARTITION BY customs_country ORDER BY import_val DESC, broker_name) AS rn FROM b
)
SELECT customs_country, broker_name, ROUND(import_val, 2) AS cleared_import_usd
FROM r WHERE rn = 1 ORDER BY customs_country"""),
("H159", ["WHERE", "conditional aggregation", "AVG"], "Columns: root_cause, resolved incidents, resolved with corrective_action 'compensated', compensated share in percent (rounded 1), average claim_amount_usd of compensated incidents (rounded 2); ordered by compensated count DESC, root_cause.",
 """SELECT root_cause, COUNT(*) AS resolved_incidents,
       SUM(CASE WHEN corrective_action = 'compensated' THEN 1 ELSE 0 END) AS compensated_incidents,
       ROUND(100.0 * SUM(CASE WHEN corrective_action = 'compensated' THEN 1 ELSE 0 END) / COUNT(*), 1) AS compensated_pct,
       ROUND(AVG(CASE WHEN corrective_action = 'compensated' THEN claim_amount_usd END), 2) AS avg_compensated_claim_usd
FROM incidents WHERE resolved = 1 GROUP BY root_cause ORDER BY compensated_incidents DESC, root_cause"""),
("H160", ["CTE x2", "anti-fanout rate", "LIMIT"], "Columns: customer name, country, non-cancelled shipments, incidents, incidents per 100 shipments rounded 2: customers with at least 50 non-cancelled shipments; top 5 highest rates.",
 """WITH sc AS (
  SELECT customer_id, COUNT(*) AS shipments FROM shipments WHERE status <> 'cancelled'
  GROUP BY customer_id HAVING COUNT(*) >= 50
), ic AS (
  SELECT s.customer_id, COUNT(*) AS incidents
  FROM incidents inc JOIN flight_cargo fc ON fc.flight_cargo_id = inc.flight_cargo_id
  JOIN shipments s ON s.shipment_id = fc.shipment_id GROUP BY s.customer_id
)
SELECT c.name, c.country, sc.shipments, COALESCE(ic.incidents, 0) AS incidents,
       ROUND(100.0 * COALESCE(ic.incidents, 0) / sc.shipments, 2) AS incidents_per_100_shipments
FROM sc JOIN customers c ON c.customer_id = sc.customer_id LEFT JOIN ic ON ic.customer_id = sc.customer_id
ORDER BY incidents_per_100_shipments DESC LIMIT 5"""),
]

TALK_EASY.update({
"E41": ("Which airports don't have customs open around the clock? Just the codes.",
        "List [[airports.iata_code]] from [[airports]] where [[airports.has_24h_customs]] = 0, sorted by code.",
        "Which stations lack 24-hour customs clearance? Give the airport codes for the night-operations review.",
        "No 24h customs where?"),
"E42": ("Which airports have five or more runways, and how many does each have?",
        "Return [[airports.iata_code]] and [[airports.runway_count]] from [[airports]] where [[airports.runway_count]] >= 5, most runways first, then by code.",
        "Which stations in the network offer five or more runways? Show the runway count per airport code.",
        "Airports with lots of runways?"),
"E43": ("How many tracking scans came in through the customer portal?",
        "Count the rows in [[tracking_events]] where [[tracking_events.recorded_by]] = 'customer_portal'.",
        "What is the volume of shipment status events captured via the customer self-service portal?",
        "Portal scans?"),
"E44": ("Which airlines were founded before 2000, and in what year?",
        "Select [[airlines.name]] and [[airlines.founded_year]] from [[airlines]] where [[airlines.founded_year]] < 2000, ordered by year.",
        "Which of our partner carriers were established before 2000? List them with their founding year.",
        "Old airlines?"),
"E45": ("Which airlines aren't pure cargo operators?",
        "List [[airlines.name]] from [[airlines]] where [[airlines.is_cargo_only]] = 0, sorted by name.",
        "Which carriers run a mixed passenger and cargo business rather than a freighter-only model?",
        "Not cargo-only airlines?"),
"E46": ("Which aircraft type can carry the most payload, and how much?",
        "From [[aircraft_types]] return [[aircraft_types.model]] and [[aircraft_types.max_payload_kg]] for the row with the highest [[aircraft_types.max_payload_kg]].",
        "Which freighter model in our fleet mix has the highest payload capability, in kg?",
        "Biggest plane?"),
"E47": ("Which aircraft types can fly at least 8,000 km, and what's their range?",
        "Select [[aircraft_types.model]], [[aircraft_types.max_range_km]] from [[aircraft_types]] where [[aircraft_types.max_range_km]] >= 8000, longest range first.",
        "Which models give us long-haul reach of 8,000 km or more? Show the range of each.",
        "Long-range models?"),
"E48": ("How many of our planes were built before 2010?",
        "Count rows in [[aircraft]] where [[aircraft.year_manufactured]] < 2010.",
        "How many airframes in the fleet were manufactured before 2010, for the fleet renewal case?",
        "How many old planes?"),
"E49": ("Which leased planes have leases ending before 2030, who are they leased from, and when do the leases end?",
        "Return [[aircraft.tail_number]], [[aircraft.lessor_name]], [[aircraft.lease_end_date]] from [[aircraft]] where [[aircraft.ownership]] = 'leased' and [[aircraft.lease_end_date]] < '2030-01-01', ordered by end date.",
        "Which leased airframes come off lease before 2030? List tail, lessor and lease expiry for the fleet planning committee.",
        "Leases ending soon?"),
"E50": ("Which plane has the most flight hours on it, and how many?",
        "From [[aircraft]] return [[aircraft.tail_number]] and [[aircraft.total_flight_hours]] of the row with the largest [[aircraft.total_flight_hours]].",
        "Which airframe carries the highest accumulated flight hours in the fleet?",
        "Most used plane?"),
"E51": ("How many customers aren't known shippers?",
        "Count rows in [[customers]] with [[customers.is_known_shipper]] = 0.",
        "How many accounts lack known-shipper security status and so need extra screening?",
        "Unscreened customers?"),
"E52": ("Which five customers have the biggest credit limits, and what are they?",
        "Return [[customers.name]] and [[customers.credit_limit_usd]] from [[customers]], top 5 by [[customers.credit_limit_usd]] descending.",
        "Who are the five accounts with the highest approved credit exposure, and at what limit?",
        "Top credit limits?"),
"E53": ("How many customers signed up with us in 2024?",
        "Count rows in [[customers]] whose [[customers.created_date]] falls in 2024.",
        "How many new accounts did we onboard in calendar year 2024?",
        "New customers last year?"),
"E54": ("What's the average credit limit of our platinum customers?",
        "Return AVG([[customers.credit_limit_usd]]) over [[customers]] where [[customers.loyalty_tier]] = 'platinum', rounded to 2 decimals.",
        "What is the mean credit line extended to platinum-tier accounts, in USD?",
        "Platinum credit?"),
"E55": ("Which warehouses aren't open 24 hours? Give me their codes.",
        "List [[warehouses.warehouse_code]] from [[warehouses]] where [[warehouses.operates_24h]] = 0, sorted.",
        "Which handling facilities do not run a 24/7 operation? Provide the warehouse codes.",
        "Warehouses that close?"),
"E56": ("Which three warehouses have the highest monthly rent, and how much is it?",
        "Return [[warehouses.warehouse_code]] and [[warehouses.monthly_rent_usd]] from [[warehouses]], top 3 by [[warehouses.monthly_rent_usd]] descending.",
        "Which three facilities carry the highest monthly lease cost, and what do we pay for each?",
        "Priciest warehouses?"),
"E57": ("On average, what duty rate do we pay on imports into Japan?",
        "Return AVG([[customs_declarations.duty_rate_pct]]) from [[customs_declarations]] where [[customs_declarations.declaration_type]] = 'import' and [[customs_declarations.customs_country]] = 'Japan', rounded to 2.",
        "What is the average import duty rate, in percent, applied to our consignments entering Japan?",
        "Japan duty rate?"),
"E58": ("How many warehouses are both bonded and high security?",
        "Count rows in [[warehouses]] with [[warehouses.is_bonded]] = 1 and [[warehouses.security_level]] = 'high'.",
        "How many facilities combine customs-bonded status with a high security rating?",
        "Bonded high-security sites?"),
"E59": ("How many crew licences run out before 2026?",
        "Count rows in [[crew_members]] whose [[crew_members.license_expiry_date]] is before '2026-01-01'.",
        "How many crew licences lapse before the start of 2026, for the compliance tracker?",
        "Licences expiring?"),
"E60": ("Who's our longest-serving crew member, going by hire date?",
        "From [[crew_members]] return [[crew_members.employee_number]], [[crew_members.first_name]], [[crew_members.last_name]], [[crew_members.hire_date]] of the earliest [[crew_members.hire_date]].",
        "Which crew member has the longest tenure with us, and when were they hired?",
        "Earliest hire?"),
"E61": ("How many damage incidents were caused by bad packaging?",
        "Count rows in [[incidents]] where [[incidents.incident_type]] = 'damage' and [[incidents.root_cause]] = 'packaging'.",
        "How many cargo damage cases trace back to packaging failures?",
        "Packaging damage count?"),
"E62": ("How many flights are still scheduled and haven't flown yet?",
        "Count rows in [[flights]] where [[flights.status]] = 'scheduled'.",
        "How many departures remain on the forward schedule?",
        "Upcoming flights?"),
"E63": ("How far is an average completed flight, in km?",
        "Return AVG([[flights.distance_km]]) over [[flights]] where [[flights.status]] = 'completed', rounded to 1 decimal.",
        "What is the average stage length of the sectors we actually operated, in kilometres?",
        "Average flight length?"),
"E64": ("How many flights got delay code 93?",
        "Count rows in [[flights]] where [[flights.delay_code]] = '93'.",
        "How many sectors were coded with IATA delay code 93 (reactionary, aircraft rotation)?",
        "Code 93 delays?"),
"E65": ("Which insurance claims are still open, and how much was claimed on each?",
        "Return [[insurance_claims.claim_number]] and [[insurance_claims.claimed_amount_usd]] from [[insurance_claims]] where [[insurance_claims.status]] is 'filed' or 'under_review', ordered by claim number.",
        "Which claims are still awaiting a decision from the insurer, and what is the claimed exposure on each?",
        "Open claims?"),
"E66": ("How much per diem have loadmasters been paid in total?",
        "Return SUM([[crew_assignments.per_diem_usd]]) from [[crew_assignments]] where [[crew_assignments.duty_role]] = 'loadmaster', rounded to 2.",
        "What is the total per diem spend on loadmaster duties, in USD?",
        "Loadmaster allowances?"),
"E67": ("How many crew assignments are rostered but not flown yet?",
        "Count rows in [[crew_assignments]] where [[crew_assignments.assignment_status]] = 'rostered'.",
        "How many crew duties are currently on the forward roster?",
        "Rostered duties?"),
"E68": ("On average, how many block minutes does a completed crew duty get credited?",
        "Return AVG([[crew_assignments.block_minutes_credited]]) over [[crew_assignments]] where [[crew_assignments.assignment_status]] = 'completed', rounded to 1.",
        "What is the average credited block time per completed crew duty, in minutes?",
        "Average block minutes?"),
"E69": ("Which maintenance companies have worked on our planes?",
        "List the DISTINCT [[maintenance_records.mro_provider]] values in [[maintenance_records]], sorted.",
        "Which MRO providers appear in our maintenance history? One line each.",
        "Who does our maintenance?"),
"E70": ("How many labour hours went into completed A-checks?",
        "Return SUM([[maintenance_records.labor_hours]]) from [[maintenance_records]] where [[maintenance_records.check_type]] = 'A_check' and [[maintenance_records.status]] = 'completed', rounded to 1.",
        "What is the total labour-hour consumption of completed A-checks?",
        "A-check hours?"),
"E71": ("Which maintenance jobs aren't finished yet, and what state are they in?",
        "Return [[maintenance_records.work_order_number]], [[maintenance_records.status]] from [[maintenance_records]] where [[maintenance_records.status]] <> 'completed', ordered by work order.",
        "Which work orders are still open (planned or in progress)? List each with its status.",
        "Open work orders?"),
"E72": ("How many fuel uplifts had some sustainable aviation fuel blended in?",
        "Count rows in [[fuel_uplifts]] where [[fuel_uplifts.saf_blend_pct]] > 0.",
        "How many refuelling events included a SAF blend, for the sustainability report?",
        "SAF uplifts?"),
"E73": ("What's the biggest single fuel bill we've had?",
        "Return MAX([[fuel_uplifts.total_cost_usd]]) from [[fuel_uplifts]].",
        "What was the highest cost of a single fuel uplift, in USD?",
        "Biggest fuel bill?"),
"E74": ("How much have we spent on fuel from Skyline Fuels?",
        "Return SUM([[fuel_uplifts.total_cost_usd]]) from [[fuel_uplifts]] where [[fuel_uplifts.supplier_name]] = 'Skyline Fuels', rounded to 2.",
        "What is our total fuel spend with the supplier Skyline Fuels?",
        "Skyline spend?"),
"E75": ("How many shipments got cancelled?",
        "Count rows in [[shipments]] where [[shipments.status]] = 'cancelled'.",
        "How many bookings were cancelled before carriage?",
        "Cancellations?"),
"E76": ("How many dangerous goods shipments do we have in each DG class?",
        "Group [[shipments]] where [[shipments.dg_class]] IS NOT NULL by [[shipments.dg_class]] and count rows, ordered by class.",
        "What is the split of our dangerous-goods bookings by hazard class?",
        "DG classes?"),
"E77": ("How many pieces of pharma cargo have been booked in total?",
        "Return SUM([[shipments.pieces]]) from [[shipments]] where [[shipments.commodity_category]] = 'pharmaceuticals'.",
        "What is the total piece count booked in the pharmaceuticals vertical?",
        "Pharma pieces?"),
"E78": ("How many shipment legs were the second leg of a connection?",
        "Count rows in [[flight_cargo]] where [[flight_cargo.leg_number]] = 2.",
        "How many onward (second-sector) legs did we handle for connecting shipments?",
        "Second legs?"),
"E79": ("How many invoices included a dangerous goods surcharge?",
        "Count rows in [[invoices]] where [[invoices.dg_surcharge_usd]] > 0.",
        "How many invoices carried a DG surcharge line?",
        "DG surcharge invoices?"),
"E80": ("How many payments haven't been reconciled yet?",
        "Count rows in [[payments]] with [[payments.is_reconciled]] = 0.",
        "How many receipts are still unreconciled in finance?",
        "Unreconciled?"),
"E81": ("How many airports do we serve in each region?",
        "Group [[airports]] by [[airports.region]] and count rows; order by region.",
        "What is the station count breakdown across geographic regions?",
        "Airports by region?"),
"E82": ("Which airports have a runway at least 4,000 metres long?",
        "Return [[airports.iata_code]] and [[airports.longest_runway_m]] from [[airports]] where [[airports.longest_runway_m]] >= 4000; order by runway length descending, then code.",
        "Which stations offer a longest runway of 4,000 metres or more for heavy freighters?",
        "Long runways?"),
"E83": ("Which three cargo hubs have the highest annual cargo capacity?",
        "Select [[airports.iata_code]] and [[airports.annual_cargo_capacity_t]] from [[airports]] where [[airports.is_cargo_hub]] = 1, ordered by capacity descending, limit 3.",
        "Identify our top three cargo hub airports by annual freight handling capacity.",
        "Biggest hubs?"),
"E84": ("Which airports in our network are in the United States?",
        "Return [[airports.iata_code]], [[airports.name]], and [[airports.city]] from [[airports]] where [[airports.country]] = 'United States', sorted by code.",
        "List all United States stations in the network with their full names and cities.",
        "US airports?"),
"E85": ("How many partner airlines don't belong to any alliance?",
        "Count rows in [[airlines]] where [[airlines.alliance]] IS NULL.",
        "How many carriers in our directory operate independently without an alliance?",
        "Non-alliance airlines?"),
"E86": ("Can you list all our airlines with where they're based?",
        "Return [[airlines.name]], [[airlines.country]], and [[airlines.headquarters_city]] from [[airlines]], ordered by name.",
        "Provide a directory of all airlines including their home country and headquarters city.",
        "Airline list?"),
"E87": ("How many airlines are in SkyFreight Alliance?",
        "Count rows in [[airlines]] where [[airlines.alliance]] = 'SkyFreight Alliance'.",
        "How many carrier partners belong to the SkyFreight Alliance?",
        "SkyFreight count?"),
"E88": ("Which airlines operate freighters only, with their IATA and ICAO codes?",
        "Return [[airlines.iata_code]], [[airlines.icao_code]], and [[airlines.name]] from [[airlines]] where [[airlines.is_cargo_only]] = 1, ordered by name.",
        "List all dedicated all-cargo carriers alongside their IATA and ICAO codes.",
        "Cargo-only airlines?"),
"E89": ("How many main-deck cargo positions does each aircraft model have?",
        "List [[aircraft_types.model]] and [[aircraft_types.main_deck_positions]] from [[aircraft_types]], ordered by positions descending, then model.",
        "Compare main-deck pallet position counts across all aircraft types in the fleet catalog.",
        "Main-deck slots?"),
"E90": ("Which aircraft types have a wingspan over 60 metres?",
        "Select [[aircraft_types.model]] and [[aircraft_types.wingspan_m]] from [[aircraft_types]] where [[aircraft_types.wingspan_m]] > 60, widest first, then model.",
        "Which freighter models exceed a 60-metre wingspan for stand-compatibility planning?",
        "Wide wingspan planes?"),
"E91": ("How much fuel per hour do the two-engine aircraft types burn?",
        "Return [[aircraft_types.model]] and [[aircraft_types.fuel_burn_kg_per_hour]] from [[aircraft_types]] where [[aircraft_types.engine_count]] = 2, sorted by burn rate ascending.",
        "List twin-engine freighter types ordered from lowest to highest hourly fuel burn.",
        "Twin-engine burn?"),
"E92": ("What's the average cruising speed of our aircraft models?",
        "Compute AVG([[aircraft_types.cruise_speed_kmh]]) across [[aircraft_types]], rounded to 1 decimal.",
        "What is the mean cruise speed in km/h across our fleet types?",
        "Average plane speed?"),
"E93": ("How many aircraft do we have in each operational status?",
        "Group [[aircraft]] by [[aircraft.status]] and count rows, ordered by status.",
        "Give a fleet headcount broken down by aircraft status.",
        "Planes by status?"),
"E94": ("Which aircraft do we own outright, and when were they built?",
        "Return [[aircraft.tail_number]] and [[aircraft.year_manufactured]] from [[aircraft]] where [[aircraft.ownership]] = 'owned', ordered by year then tail number.",
        "List all company-owned airframes with their manufacture year, oldest first.",
        "Owned planes?"),
"E95": ("How many planes are currently active?",
        "Count rows in [[aircraft]] where [[aircraft.status]] = 'active'.",
        "What is the current count of active airframes in the fleet?",
        "Active planes?"),
"E96": ("How many planes haven't had a recorded heavy maintenance check yet?",
        "Count rows in [[aircraft]] where [[aircraft.last_heavy_check_date]] IS NULL.",
        "How many airframes have no heavy check date on record?",
        "No heavy check?"),
"E97": ("How many customers do we have of each business type?",
        "Group [[customers]] by [[customers.customer_type]] and count rows, ordered by type.",
        "Provide a breakdown of active customer accounts by business segment.",
        "Customer types?"),
"E98": ("What's the average credit limit in each sales region?",
        "Group [[customers]] by [[customers.sales_region]] and return AVG([[customers.credit_limit_usd]]) rounded to 2 decimals, ordered by region.",
        "What is the mean customer credit limit across each commercial sales region?",
        "Credit limit by region?"),
"E99": ("Which customers don't have a website listed?",
        "Return [[customers.name]] and [[customers.country]] from [[customers]] where [[customers.website]] IS NULL, ordered by name then country.",
        "Identify customer accounts missing a corporate website URL in CRM.",
        "Missing websites?"),
"E100": ("How many customers are on 60-day payment terms?",
        "Count rows in [[customers]] where [[customers.payment_terms_days]] = 60.",
        "How many accounts have been granted Net-60 credit terms?",
        "60-day customers?"),
"E101": ("What's the highest credit limit any customer has?",
        "Return MAX([[customers.credit_limit_usd]]) from [[customers]].",
        "What is the single largest credit limit extended across our customer base?",
        "Top credit limit?"),
"E102": ("Which five warehouses can hold the most cargo in tonnes?",
        "Select [[warehouses.warehouse_code]] and [[warehouses.capacity_tonnes]] from [[warehouses]], ordered by capacity descending, limit 5.",
        "List the top five warehouses by total cargo storage tonnage capacity.",
        "Biggest warehouses?"),
"E103": ("How many warehouses have a dangerous-goods area?",
        "Count rows in [[warehouses]] where [[warehouses.has_dg_area]] = 1.",
        "How many warehouse facilities are equipped with a dangerous-goods handling area?",
        "DG warehouses?"),
"E104": ("On average, how cold do our chilled warehouses go?",
        "Compute AVG([[warehouses.min_temperature_c]]) across [[warehouses]] where [[warehouses.min_temperature_c]] IS NOT NULL, rounded to 1 decimal.",
        "What is the mean minimum operating temperature across warehouses with cold rooms?",
        "Cold room temp?"),
"E105": ("How many dock doors do we have at standard versus high-security warehouses?",
        "Group [[warehouses]] by [[warehouses.security_level]] and return SUM([[warehouses.dock_door_count]]), ordered by security level.",
        "Total the number of loading dock doors by warehouse security classification.",
        "Dock doors by security?"),
"E106": ("How many of our warehouses opened before the year 2000?",
        "Count rows in [[warehouses]] where [[warehouses.opened_year]] < 2000.",
        "How many warehouse facilities in the network were established prior to 2000?",
        "Old warehouses?"),
"E107": ("How many active crew members do we have in each rank?",
        "Group [[crew_members]] by [[crew_members.crew_rank]] where [[crew_members.is_active]] = 1 and count rows, ordered by rank.",
        "Summarize active flight and loadmaster headcount by crew rank.",
        "Active crew by rank?"),
"E108": ("Who are our five most experienced captains by flight hours?",
        "Select [[crew_members.employee_number]], [[crew_members.first_name]], [[crew_members.last_name]], and [[crew_members.total_flight_hours]] from [[crew_members]] where [[crew_members.crew_rank]] = 'captain', ordered by hours descending, limit 5.",
        "Identify the top five captains ranked by cumulative career flight hours.",
        "Top captains?"),
"E109": ("How many crew members are currently inactive?",
        "Count rows in [[crew_members]] where [[crew_members.is_active]] = 0.",
        "How many personnel records in the crew roster are marked inactive?",
        "Inactive crew?"),
"E110": ("What are the lowest and highest seniority numbers among our crew?",
        "Return MIN([[crew_members.seniority_number]]) and MAX([[crew_members.seniority_number]]) from [[crew_members]].",
        "Report the minimum and maximum crew seniority numbers on file.",
        "Seniority range?"),
"E111": ("How many flights do we have in each status?",
        "Group [[flights]] by [[flights.status]] and count rows, ordered by status.",
        "Provide a flight count summary broken down by operational status.",
        "Flights by status?"),
"E112": ("Why were our cancelled flights called off, and how many for each reason?",
        "Group [[flights]] by [[flights.cancellation_reason]] where [[flights.status]] = 'cancelled' and count rows; order by count descending, then reason.",
        "Break down cancelled flights by cancellation cause from most to least frequent.",
        "Cancellation reasons?"),
"E113": ("What was the average takeoff weight on completed flights?",
        "Compute AVG([[flights.takeoff_weight_kg]]) from [[flights]] where [[flights.status]] = 'completed', rounded to 0 decimals.",
        "What is the mean actual takeoff weight in kilograms across operated flights?",
        "Average takeoff weight?"),
"E114": ("How many flights got a delay code?",
        "Count rows in [[flights]] where [[flights.delay_code]] IS NOT NULL.",
        "How many flights logged an IATA delay reason code?",
        "Delayed flights?"),
"E115": ("How many flights were scheduled in the first quarter of 2025?",
        "Count rows in [[flights]] where [[flights.scheduled_departure]] >= '2025-01-01' and < '2025-04-01'.",
        "What was the total scheduled flight count for Q1 2025 across all statuses?",
        "Q1 2025 flights?"),
"E116": ("How many crew assignments had the crew member as pilot flying?",
        "Count rows in [[crew_assignments]] where [[crew_assignments.is_pilot_flying]] = 1.",
        "How many flight-duty assignments recorded the pilot-flying designation?",
        "Pilot flying duties?"),
"E117": ("How many crew assignments fall under each duty role?",
        "Group [[crew_assignments]] by [[crew_assignments.duty_role]] and count rows, ordered by role.",
        "Summarize total crew duty assignments by assigned flight role.",
        "Assignments by role?"),
"E118": ("What's the average rest time crew get before a duty when it's recorded?",
        "Compute AVG([[crew_assignments.rest_minutes_before]]) in [[crew_assignments]] where [[crew_assignments.rest_minutes_before]] IS NOT NULL, rounded to 1 decimal.",
        "What is the average pre-duty rest duration in minutes across logged crew sectors?",
        "Average crew rest?"),
"E119": ("What was the highest single per-diem allowance paid on a crew duty?",
        "Return MAX([[crew_assignments.per_diem_usd]]) from [[crew_assignments]].",
        "What is the maximum per-diem payout recorded on any crew assignment?",
        "Max per diem?"),
"E120": ("How many maintenance work orders do we have of each check type?",
        "Group [[maintenance_records]] by [[maintenance_records.check_type]] and count rows, ordered by check type.",
        "Provide a count of maintenance work orders grouped by check classification.",
        "Maintenance by type?"),
"E121": ("How much did we spend in total on labor for finished maintenance jobs?",
        "Return SUM([[maintenance_records.labor_cost_usd]]) from [[maintenance_records]] where [[maintenance_records.status]] = 'completed', rounded to 2 decimals.",
        "What is the total completed maintenance labor expenditure in USD?",
        "Maintenance labor spend?"),
"E122": ("How many maintenance jobs left at least one deferred item behind?",
        "Count rows in [[maintenance_records]] where [[maintenance_records.deferred_items_count]] > 0.",
        "How many maintenance work orders had one or more deferred defects?",
        "Jobs with deferrals?"),
"E123": ("How many labor hours does a finished B-check take on average?",
        "Compute AVG([[maintenance_records.labor_hours]]) in [[maintenance_records]] where [[maintenance_records.check_type]] = 'B_check' and [[maintenance_records.status]] = 'completed', rounded to 1 decimal.",
        "What is the mean labor-hour requirement for completed B-check events?",
        "B-check hours?"),
"E124": ("How many fuel uplifts were done by hydrant versus truck?",
        "Group [[fuel_uplifts]] by [[fuel_uplifts.delivery_method]] and count rows, ordered by method.",
        "Compare refueling event counts by delivery method.",
        "Fuel by method?"),
"E125": ("How much have we spent with each fuel supplier?",
        "Group [[fuel_uplifts]] by [[fuel_uplifts.supplier_name]] and return SUM([[fuel_uplifts.total_cost_usd]]) rounded to 2 decimals; highest spend first, then supplier.",
        "Rank aviation fuel suppliers by total invoiced uplift spend.",
        "Spend per fuel supplier?"),
"E126": ("What's the average price per litre for Jet A-1 fuel?",
        "Compute AVG([[fuel_uplifts.price_usd_per_litre]]) in [[fuel_uplifts]] where [[fuel_uplifts.fuel_type]] = 'Jet A-1', rounded to 4 decimals.",
        "What is the mean unit price in USD per litre for Jet A-1 uplifts?",
        "Jet A-1 price?"),
"E127": ("How many kilograms of CO2 did all our fuel uplifts produce in total?",
        "Return SUM([[fuel_uplifts.co2_emissions_kg]]) from [[fuel_uplifts]].",
        "Report total carbon dioxide emissions in kilograms across all fuel uplifts.",
        "Total CO2?"),
"E128": ("How many shipments do we have in each commodity category?",
        "Group [[shipments]] by [[shipments.commodity_category]] and count rows; most first, then category.",
        "Break down total shipment bookings by commodity vertical.",
        "Shipments by commodity?"),
"E129": ("How many shipments are in each booking status?",
        "Group [[shipments]] by [[shipments.status]] and count rows, ordered by status.",
        "Report shipment counts across each lifecycle status.",
        "Shipments by status?"),
"E130": ("What's the total chargeable weight of all delivered shipments?",
        "Compute SUM([[shipments.chargeable_weight_kg]]) in [[shipments]] where [[shipments.status]] = 'delivered', rounded to 1 decimal.",
        "What is the aggregate chargeable tonnage in kilograms across delivered air waybills?",
        "Delivered chargeable weight?"),
"E131": ("How many shipments are missing a customer reference number?",
        "Count rows in [[shipments]] where [[shipments.customer_reference]] IS NULL.",
        "How many booked shipments lack an external customer reference?",
        "Missing customer ref?"),
"E132": ("Which five shipments have the highest declared value?",
        "Select [[shipments.awb_number]] and [[shipments.declared_value_usd]] from [[shipments]], ordered by value descending, limit 5.",
        "Identify the top five shipments by declared cargo value in USD.",
        "Most valuable shipments?"),
"E133": ("How many cargo legs used each type of ULD?",
        "Group [[flight_cargo]] by [[flight_cargo.uld_type]] and count rows, ordered by ULD type.",
        "Summarize flight-cargo sector allocations by ULD container type.",
        "Legs by ULD?"),
"E134": ("How many cargo legs were secured with a seal number?",
        "Count rows in [[flight_cargo]] where [[flight_cargo.seal_number]] IS NOT NULL.",
        "How many flight-cargo legs had a security seal recorded?",
        "Sealed cargo legs?"),
"E135": ("How many cargo legs are planned versus already flown?",
        "Group [[flight_cargo]] by [[flight_cargo.leg_status]] and count rows, ordered by leg status.",
        "Compare cargo sector counts between planned and flown statuses.",
        "Cargo leg status?"),
"E136": ("How many cargo legs have already been flown on the main deck?",
        "Count rows in [[flight_cargo]] where [[flight_cargo.deck]] = 'main' and [[flight_cargo.leg_status]] = 'flown'.",
        "How many flown cargo sectors were loaded on the main deck?",
        "Main-deck flown?"),
"E137": ("How many invoices were sent through each delivery channel?",
        "Group [[invoices]] by [[invoices.sent_via]] and count rows, ordered by channel.",
        "Report invoice distribution counts across billing delivery channels.",
        "Invoices by channel?"),
"E138": ("For each invoice status, how many invoices are there and how much money is that?",
        "Group [[invoices]] by [[invoices.status]]; return COUNT(*) and SUM([[invoices.amount_usd]]) rounded to 2 decimals, ordered by status.",
        "Summarize invoice volume and total billed USD by settlement status.",
        "Invoices by status?"),
"E139": ("What's the total base freight charge across all invoices?",
        "Return SUM([[invoices.freight_charge_usd]]) from [[invoices]], rounded to 2 decimals.",
        "What is the cumulative core freight revenue excluding fees and surcharges?",
        "Total freight charges?"),
"E140": ("How many invoices are completely unpaid right now?",
        "Count rows in [[invoices]] where [[invoices.status]] = 'unpaid'.",
        "How many issued invoices currently carry an unpaid balance with zero payments?",
        "Unpaid invoices?"),
"E141": ("For each original currency, how many payments did we receive and what's the total USD?",
        "Group [[payments]] by [[payments.original_currency]]; return COUNT(*) and SUM([[payments.amount_usd]]) rounded to 2 decimals, ordered by count descending, then currency.",
        "Break down receipt count and USD value by original settlement currency.",
        "Payments by currency?"),
"E142": ("How much have we lost to bank charges across all payments?",
        "Return SUM([[payments.bank_charges_usd]]) from [[payments]], rounded to 2 decimals.",
        "What are the cumulative bank processing fees deducted across all receipts?",
        "Total bank fees?"),
"E143": ("How many payments were originally made in a currency other than US dollars?",
        "Count rows in [[payments]] where [[payments.original_currency]] <> 'USD'.",
        "How many customer receipts were remitted in a non-USD currency?",
        "Foreign currency payments?"),
"E144": ("What was the biggest single payment we've received?",
        "Return MAX([[payments.amount_usd]]) from [[payments]].",
        "What is the largest individual payment amount settled in USD?",
        "Largest payment?"),
"E145": ("How many incidents of each type have been reported?",
        "Group [[incidents]] by [[incidents.incident_type]] and count rows; most first, then type.",
        "Rank operational incident categories by total reported occurrence count.",
        "Incidents by type?"),
"E146": ("Who has been reporting incidents, and how many came from each source?",
        "Group [[incidents]] by [[incidents.reported_by]] and count rows, ordered by reporter.",
        "Summarize incident counts by reporting party.",
        "Who reports incidents?"),
"E147": ("For delay incidents, how many minutes was the delay on average?",
        "Compute AVG([[incidents.delay_minutes]]) in [[incidents]] where [[incidents.incident_type]] = 'delay', rounded to 1 decimal.",
        "What is the average cargo delay duration in minutes across delay-type incidents?",
        "Average delay incident?"),
"E148": ("How many high-severity incidents are still open?",
        "Count rows in [[incidents]] where [[incidents.severity]] = 'high' and [[incidents.resolved]] = 0.",
        "How many unresolved operational incidents are classified as high severity?",
        "Open high-severity?"),
"E149": ("How many insurance claims sit in each status?",
        "Group [[insurance_claims]] by [[insurance_claims.status]] and count rows, ordered by status.",
        "Provide a count of insurance claims grouped by adjudication status.",
        "Claims by status?"),
"E150": ("How much money has been paid out on settled insurance claims?",
        "Return SUM([[insurance_claims.approved_amount_usd]]) from [[insurance_claims]] where [[insurance_claims.status]] = 'paid', rounded to 2 decimals.",
        "What is the total dollar payout on insurance claims with paid status?",
        "Total paid claims?"),
"E151": ("How many insurance claims fall under each coverage type?",
        "Group [[insurance_claims]] by [[insurance_claims.coverage_type]] and count rows, ordered by coverage type.",
        "Compare claim counts across insurance policy coverage types.",
        "Claims by coverage?"),
"E152": ("Why were insurance claims turned down, and how often for each reason?",
        "Group [[insurance_claims]] by [[insurance_claims.rejection_reason]] where [[insurance_claims.status]] = 'rejected' and count rows; most first, then reason.",
        "Rank the denial causes for rejected cargo insurance claims.",
        "Claim rejection reasons?"),
"E153": ("How many export versus import customs declarations do we have?",
        "Group [[customs_declarations]] by [[customs_declarations.declaration_type]] and count rows, ordered by type.",
        "Report customs filing volumes split between export and import declarations.",
        "Export vs import filings?"),
"E154": ("What are the total customs duties and VAT charged across all import declarations?",
        "Return SUM([[customs_declarations.duty_amount_usd]]) and SUM([[customs_declarations.vat_amount_usd]]) from [[customs_declarations]] where [[customs_declarations.declaration_type]] = 'import', rounded to 2 decimals.",
        "Summarize total import duties and value-added taxes assessed across border filings.",
        "Total import duty and VAT?"),
"E155": ("How many customs inspections ended with a discrepancy?",
        "Count rows in [[customs_declarations]] where [[customs_declarations.inspection_result]] = 'discrepancy'.",
        "How many customs examinations resulted in a discrepancy finding?",
        "Customs discrepancies?"),
"E156": ("How many customs declarations did each broker handle?",
        "Group [[customs_declarations]] by [[customs_declarations.broker_name]] and count rows; most first, then broker.",
        "Rank customs brokerage partners by total declaration volume handled.",
        "Filings per broker?"),
"E157": ("How many tracking scans of each event code have been logged?",
        "Group [[tracking_events]] by [[tracking_events.event_code]] and count rows; most first, then event code.",
        "Rank IATA cargo milestone event codes by scan frequency.",
        "Tracking scans by code?"),
"E158": ("How many tracking events came from each recording source?",
        "Group [[tracking_events]] by [[tracking_events.recorded_by]] and count rows, ordered by recorder.",
        "Break down tracking milestone counts by capture channel.",
        "Tracking by source?"),
"E159": ("How many temperature probe scans recorded below zero degrees Celsius?",
        "Count rows in [[tracking_events]] where [[tracking_events.temperature_c]] < 0.",
        "How many cold-chain telemetry scans captured sub-zero temperatures?",
        "Below-zero scans?"),
"E160": ("What's the average scale weight measured at goods acceptance (RCS)?",
        "Compute AVG([[tracking_events.weight_kg]]) in [[tracking_events]] where [[tracking_events.event_code]] = 'RCS', rounded to 1 decimal.",
        "What is the mean accepted cargo scale weight in kilograms at RCS milestone scans?",
        "Average RCS weight?"),
})

TALK_MODERATE.update({
"M41": ("What's the home hub airport of each airline?",
        "Join [[airlines]] to [[airports]] on [[airlines.home_hub_airport_id]] = [[airports.airport_id]]; return [[airlines.name]] and [[airports.iata_code]], ordered by airline name.",
        "Where is each carrier's home hub? Give the airport code per airline.",
        "Airline hubs?"),
"M42": ("How many of our planes are Airbus and how many are Boeing?",
        "Join [[aircraft]] to [[aircraft_types]] on [[aircraft.type_id]] and count [[aircraft]] rows per [[aircraft_types.manufacturer]], ordered by manufacturer.",
        "What is the fleet split by airframe manufacturer?",
        "Fleet by maker?"),
"M43": ("Which countries have at least five of our customers, and how many each?",
        "Group [[customers]] by [[customers.country]], count rows, keep groups with COUNT(*) >= 5; order by count descending, then country.",
        "In which countries do we hold five or more customer accounts? Rank them by account count.",
        "Where are most customers?"),
"M44": ("How many completed flights left from each European airport?",
        "Join [[flights]] to [[airports]] on [[flights.origin_airport_id]]; for [[airports.region]] = 'europe' and [[flights.status]] = 'completed', count per [[airports.iata_code]], most first.",
        "How many completed departures did each European station generate? Rank the stations.",
        "Europe departures?"),
"M45": ("How do our flights break down by type and status?",
        "Group [[flights]] by [[flights.flight_type]] and [[flights.status]], count rows, order by type then status.",
        "Give me the flight count matrix of scheduled vs charter operations by flight status.",
        "Flights by type and status?"),
"M46": ("Which planes have never had a single flight?",
        "Return [[aircraft.tail_number]] for rows in [[aircraft]] with no matching row in [[flights]] on [[flights.aircraft_id]], sorted.",
        "Which airframes have not been assigned to any flight at all?",
        "Planes not flying?"),
"M47": ("Which customers have never shipped anything with us?",
        "Return [[customers.name]] from [[customers]] that have no row in [[shipments]] with the same [[shipments.customer_id]], sorted by name.",
        "Which accounts have zero shipment activity on record?",
        "Inactive customers?"),
"M48": ("For each airline, how many active crew do they have, and how many of them are captains?",
        "Join [[crew_members]] to [[airlines]]; for [[crew_members.is_active]] = 1 return per [[airlines.name]] COUNT(*) and the count where [[crew_members.crew_rank]] = 'captain'; order by airline name.",
        "What is each carrier's active crew headcount, and how many commanders are in it?",
        "Crew per airline?"),
"M49": ("At which five airports did we take on the most fuel, in litres?",
        "Join [[fuel_uplifts]] to [[airports]] on [[fuel_uplifts.airport_id]]; SUM([[fuel_uplifts.quantity_litres]]) per [[airports.iata_code]]; top 5 descending.",
        "Which five stations account for the largest fuel uplift volumes, in litres?",
        "Where do we fuel most?"),
"M50": ("Which airline uses the most sustainable aviation fuel on average?",
        "Join [[fuel_uplifts]] to [[flights]], [[aircraft]] and [[airlines]]; AVG([[fuel_uplifts.saf_blend_pct]]) per [[airlines.name]] rounded to 2, highest first.",
        "Rank the carriers by their average SAF blend percentage across all uplifts.",
        "SAF by airline?"),
"M51": ("How many AOG jobs has each maintenance company handled?",
        "Count rows of [[maintenance_records]] with [[maintenance_records.is_aog]] = 1 per [[maintenance_records.mro_provider]]; order by count descending, then provider.",
        "Which MRO providers handle our aircraft-on-ground events, and how many each?",
        "AOG by MRO?"),
"M52": ("Which five planes cost the most to maintain, counting finished jobs only?",
        "Join [[maintenance_records]] to [[aircraft]]; for [[maintenance_records.status]] = 'completed' SUM([[maintenance_records.parts_cost_usd]] + [[maintenance_records.labor_cost_usd]]) per [[aircraft.tail_number]], rounded to 2; top 5.",
        "Which five airframes drove the highest completed maintenance spend (parts plus labour)?",
        "Most expensive planes to fix?"),
"M53": ("Which airports have done at least 30 maintenance jobs, and how many?",
        "Join [[maintenance_records]] to [[airports]] on [[maintenance_records.airport_id]]; count per [[airports.iata_code]] with HAVING COUNT(*) >= 30; order by count descending, code.",
        "Which stations are our main maintenance bases, with 30 or more work orders each?",
        "Maintenance bases?"),
"M54": ("Which five airports received the most delivered shipments?",
        "Join [[shipments]] to [[airports]] on [[shipments.destination_airport_id]]; count rows with [[shipments.status]] = 'delivered' per [[airports.iata_code]]; top 5.",
        "What are our top five inbound destinations by delivered shipments?",
        "Top destinations?"),
"M55": ("For each type of customer, how many shipments and how much declared value do we have?",
        "Join [[shipments]] to [[customers]]; per [[customers.customer_type]] return COUNT(*) and SUM([[shipments.declared_value_usd]]) rounded to 2, ordered by type.",
        "Break down shipment volume and declared cargo value by customer segment.",
        "Value by customer type?"),
"M56": ("How many temperature-controlled shipments were booked each month?",
        "Count [[shipments]] with [[shipments.is_temperature_controlled]] = 1 grouped by substr([[shipments.booking_date]], 1, 7), ordered by month.",
        "What is the monthly booking trend for our temperature-controlled product?",
        "Cold shipments per month?"),
"M57": ("For each kind of ULD, how many legs did we load and how heavy was the average shipment on them?",
        "Join [[flight_cargo]] to [[shipments]]; per [[flight_cargo.uld_type]] return COUNT(*) and AVG([[shipments.total_weight_kg]]) rounded to 1; order by ULD type.",
        "By unit load device type, how many legs were built and what was the average shipment weight per leg?",
        "ULD stats?"),
"M58": ("How many unpaid invoices are past their due date, by customer region?",
        "Join [[invoices]] to [[shipments]] and [[customers]]; count invoices with [[invoices.status]] <> 'paid' and [[invoices.due_date]] < '2025-12-20' per [[customers.sales_region]]; most first.",
        "Where is our overdue receivables count concentrated, by sales region?",
        "Overdue invoices by region?"),
"M59": ("What's the average invoice for each service level?",
        "Join [[invoices]] to [[shipments]]; AVG([[invoices.amount_usd]]) per [[shipments.service_level]] rounded to 2, ordered by service level.",
        "What is the average billed value per shipment for each product tier (express, standard, economy)?",
        "Invoice size by service?"),
"M60": ("For each foreign currency we got paid in, how many payments were there and what were they worth in dollars?",
        "From [[payments]] where [[payments.original_currency]] <> 'USD', group by [[payments.original_currency]]: COUNT(*) and SUM([[payments.amount_usd]]) rounded to 2; largest sum first.",
        "What is our non-dollar cash collection by currency, in count and USD value?",
        "Foreign currency payments?"),
"M61": ("Which five customers paid the most in bank charges?",
        "Join [[payments]] to [[customers]] on [[payments.customer_id]]; SUM([[payments.bank_charges_usd]]) per [[customers.name]] rounded to 2; top 5.",
        "Which five accounts incur the highest bank fees on their remittances?",
        "Bank fees by customer?"),
"M62": ("For each root cause, how many incidents were there and how many got resolved?",
        "Group [[incidents]] by [[incidents.root_cause]]: COUNT(*) and the count with [[incidents.resolved]] = 1; order by root cause.",
        "Give the incident count and the resolved count per root cause category.",
        "Incidents by cause?"),
"M63": ("Which airline's flights had the most cargo incidents?",
        "Join [[incidents]] to [[flight_cargo]], [[flights]], [[aircraft]] and [[airlines]]; count incidents per [[airlines.name]], most first.",
        "Rank the operating carriers by the number of cargo incidents on their flights.",
        "Incidents per airline?"),
"M64": ("Which customers have filed three or more insurance claims, and how much have they claimed?",
        "Join [[insurance_claims]] to [[customers]] on [[insurance_claims.customer_id]]; per [[customers.name]] COUNT(*) and SUM([[insurance_claims.claimed_amount_usd]]) rounded to 2; HAVING COUNT(*) >= 3; order by count descending, name.",
        "Which accounts are repeat claimants (three or more claims), and what is their total claimed amount?",
        "Frequent claimants?"),
"M65": ("In which countries do our customs declarations get held, and how often?",
        "Count rows of [[customs_declarations]] with [[customs_declarations.status]] = 'held' per [[customs_declarations.customs_country]]; most first, then country.",
        "Which customs jurisdictions hold our declarations most often?",
        "Customs holds?"),
"M66": ("Which five kinds of goods brought in the most import value through customs?",
        "From [[customs_declarations]] with [[customs_declarations.declaration_type]] = 'import', SUM([[customs_declarations.customs_value_usd]]) per [[customs_declarations.goods_description]] rounded to 2; top 5.",
        "What are our top five import commodities by declared customs value?",
        "Top imports?"),
"M67": ("Which five warehouses handle the most customs paperwork?",
        "Join [[customs_declarations]] to [[warehouses]] on [[customs_declarations.warehouse_id]]; count per [[warehouses.warehouse_code]]; top 5.",
        "Which five facilities process the highest number of customs declarations?",
        "Busiest customs warehouses?"),
"M68": ("At which five airports do customers get notified to pick up cargo most often?",
        "Join [[tracking_events]] to [[airports]]; count rows with [[tracking_events.event_code]] = 'NFD' per [[airports.iata_code]]; top 5.",
        "Which five stations issue the most notifications for delivery (NFD)?",
        "Most NFDs?"),
"M69": ("Which airports have shipments marked delivered that were never actually handed over?",
        "Join [[shipments]] to [[airports]] on [[shipments.destination_airport_id]]; count [[shipments]] with [[shipments.status]] = 'delivered' and no [[tracking_events]] row with [[tracking_events.event_code]] = 'DLV'; per [[airports.iata_code]], most first.",
        "Where do we have landed-but-not-released consignments (delivered status, no DLV handover scan), by destination?",
        "Delivered but not handed over?"),
"M70": ("Which three pilots have flown the most completed sectors as pilot flying?",
        "Join [[crew_assignments]] to [[crew_members]]; count rows with [[crew_assignments.is_pilot_flying]] = 1 and [[crew_assignments.assignment_status]] = 'completed' per [[crew_members.employee_number]]; top 3 (ties by employee number).",
        "Who are the three most active handling pilots by completed sectors flown?",
        "Who flies the most?"),
"M71": ("At each base, how many active captains are there and how many flight hours do they average?",
        "Join [[crew_members]] to [[airports]] on [[crew_members.base_airport_id]]; for [[crew_members.crew_rank]] = 'captain' and [[crew_members.is_active]] = 1, COUNT(*) and AVG([[crew_members.total_flight_hours]]) rounded to 0 per [[airports.iata_code]]; order by code.",
        "What is the active captain headcount and average experience (flight hours) at each crew base?",
        "Captains per base?"),
"M72": ("How much per diem has each airline paid its crew on completed duties?",
        "Join [[crew_assignments]] to [[crew_members]] and [[airlines]] (via [[crew_members.airline_id]]); SUM([[crew_assignments.per_diem_usd]]) where [[crew_assignments.assignment_status]] = 'completed', rounded to 2, per [[airlines.name]]; largest first.",
        "Rank the carriers by crew per diem cost on completed duties.",
        "Per diem by airline?"),
"M73": ("How late do completed flights leave in each kind of weather?",
        "From [[flights]] where [[flights.status]] = 'completed' and [[flights.weather_at_departure]] IS NOT NULL: per weather COUNT(*) and AVG(([[flights.actual_departure]] - [[flights.scheduled_departure]]) in minutes) rounded to 1; worst first.",
        "What is the average departure delay by weather condition at departure?",
        "Weather delays?"),
"M74": ("How many flights were cancelled each month?",
        "Count [[flights]] with [[flights.status]] = 'cancelled' grouped by substr([[flights.scheduled_departure]], 1, 7), ordered by month.",
        "Show the monthly flight cancellation count.",
        "Cancellations per month?"),
"M75": ("How many owned and how many leased planes does each airline have?",
        "LEFT JOIN [[airlines]] to [[aircraft]]; per [[airlines.name]] count rows with [[aircraft.ownership]] = 'owned' and with 'leased' (0 if none); order by airline name.",
        "What is the owned versus leased fleet mix for each carrier?",
        "Owned vs leased?"),
"M76": ("For each Asia-Pacific airport, how many warehouses and how much floor space do we have?",
        "Join [[warehouses]] to [[airports]]; for [[airports.region]] = 'asia_pacific' return COUNT(*) and SUM([[warehouses.floor_area_m2]]) per [[airports.iata_code]]; largest area first.",
        "What is our warehouse footprint (facilities and square metres) at each Asia-Pacific station?",
        "APAC warehouse space?"),
"M77": ("For express shipments, how many days do customers give us between booking and requested delivery, by origin airport?",
        "Join [[shipments]] to [[airports]] on [[shipments.origin_airport_id]]; for [[shipments.service_level]] = 'express' AVG(julianday([[shipments.requested_delivery_date]]) - julianday([[shipments.booking_date]])) rounded to 2 per [[airports.iata_code]]; order by code.",
        "What lead time do express customers request from booking to delivery, by origin station?",
        "Express lead times?"),
"M78": ("For each payment term, how many invoices are there and what's the average amount?",
        "Group [[invoices]] by [[invoices.payment_terms_days]]: COUNT(*) and AVG([[invoices.amount_usd]]) rounded to 2; order by terms.",
        "Break down invoice count and average ticket size by credit terms.",
        "Invoices by terms?"),
"M79": ("Which customers ship dangerous goods most often (at least 8 times)?",
        "Join [[shipments]] to [[customers]]; count rows with [[shipments.is_dangerous_goods]] = 1 per [[customers.name]], HAVING COUNT(*) >= 8; order by count descending, name.",
        "Which accounts are our heavy DG shippers, with eight or more dangerous-goods bookings?",
        "Big DG customers?"),
"M80": ("For each aircraft model, how much fuel does a flight burn on average?",
        "Join [[fuel_uplifts]] to [[flights]], [[aircraft]] and [[aircraft_types]]; AVG([[fuel_uplifts.fuel_burned_kg]]) per [[aircraft_types.model]] rounded to 0; highest first.",
        "What is the average trip fuel burn per sector for each fleet type?",
        "Fuel burn by model?"),
"M81": ("How many warehouses are at each airport, including airports with none?",
        "LEFT JOIN [[airports]] to [[warehouses]] on [[airports.airport_id]] = [[warehouses.airport_id]]; return [[airports.iata_code]] and COUNT([[warehouses.warehouse_id]]); most first, then code.",
        "Report warehouse count per station across the full airport network, keeping stations with zero.",
        "Warehouses per airport?"),
"M82": ("What's the total monthly warehouse rent in each airport's country?",
        "Join [[warehouses]] to [[airports]]; return [[airports.country]] and SUM([[warehouses.monthly_rent_usd]]) rounded to 2 decimals; highest total first, then country.",
        "Summarize total monthly warehouse lease expenditure by country.",
        "Warehouse rent by country?"),
"M83": ("Which airports have at least two 24-hour customs-bonded warehouses?",
        "Join [[warehouses]] to [[airports]] where [[warehouses.is_bonded]] = 1 and [[warehouses.operates_24h]] = 1; group by airport with HAVING COUNT(*) >= 2; return [[airports.iata_code]] and count, most first, then code.",
        "Identify stations operating two or more around-the-clock bonded warehouse facilities.",
        "Airports with 24h bonded hubs?"),
"M84": ("How big are each operator's warehouses on average in square metres?",
        "Group [[warehouses]] by [[warehouses.operator_name]]; return operator and AVG([[warehouses.floor_area_m2]]) rounded to 0 decimals; largest first, then operator.",
        "Compare average warehouse floor area by ground-handling operator.",
        "Warehouse size by operator?"),
"M85": ("Which airports don't have a warehouse with a dangerous-goods area?",
        "Return [[airports.iata_code]] from [[airports]] where NOT EXISTS a row in [[warehouses]] with [[warehouses.airport_id]] = [[airports.airport_id]] and [[warehouses.has_dg_area]] = 1; sorted by code.",
        "List network stations lacking any warehouse facility equipped with a dangerous-goods handling zone.",
        "Airports without DG space?"),
"M86": ("How many pickup notifications and final delivery scans happened at bonded warehouses, per operator?",
        "Join [[tracking_events]] to [[warehouses]] where [[warehouses.is_bonded]] = 1 and [[tracking_events.event_code]] IN ('NFD', 'DLV'); count per [[warehouses.operator_name]]; most first, then operator.",
        "Quantify bonded handover scan volume (NFD and DLV milestones) by warehouse operator.",
        "Bonded handovers by handler?"),
"M87": ("How many completed flights stayed within a single country, broken down by country?",
        "Join [[flights]] to [[airports]] twice (origin and destination) where [[flights.status]] = 'completed' and both airports share the same [[airports.country]]; count per country, most first.",
        "Report completed domestic flight counts per country where origin and destination are in the same country.",
        "Domestic flights by country?"),
"M88": ("For shipments crossing between different world regions, how many leave each origin region and how heavy are they?",
        "Join [[shipments]] to [[airports]] twice (origin and destination); keep [[shipments.status]] <> 'cancelled' and different [[airports.region]] values; per origin region return count and SUM([[shipments.total_weight_kg]]) / 1000.0 rounded to 1; most first.",
        "Break down inter-regional non-cancelled shipment volume and actual tonnage by originating region.",
        "Cross-region cargo?"),
"M89": ("How many total flight hours have all aircraft of each model logged?",
        "Join [[aircraft]] to [[aircraft_types]]; per [[aircraft_types.model]] return SUM([[aircraft.total_flight_hours]]); highest first, then model.",
        "Aggregate cumulative fleet flight hours across each aircraft type.",
        "Fleet hours by model?"),
"M90": ("How many aircraft are based at each home airport?",
        "Join [[aircraft]] to [[airports]] on [[aircraft.home_airport_id]] = [[airports.airport_id]]; return [[airports.iata_code]] and count; most first, then code.",
        "Show the distribution of fleet airframes by home base station.",
        "Planes per home base?"),
"M91": ("For each leasing company, how many leased aircraft do we fly from them and what's their average flight cycles?",
        "Filter [[aircraft]] to [[aircraft.ownership]] = 'leased'; group by [[aircraft.lessor_name]]; return count and AVG([[aircraft.total_cycles]]) rounded to 0; most aircraft first, then lessor.",
        "Summarize leased fleet count and average airframe cycles by aircraft lessor.",
        "Leased fleet by lessor?"),
"M92": ("For each airline, how many completed flights did it operate and what percentage were charters?",
        "Join [[flights]] to [[aircraft]] and [[airlines]]; for [[flights.status]] = 'completed', return [[airlines.name]], COUNT(*), and percent with [[flights.flight_type]] = 'charter' rounded to 1; ordered by airline name.",
        "Compare completed flight volume and charter mix percentage across partner carriers.",
        "Charter share by airline?"),
"M93": ("How many completed flights did each aircraft model fly, and what was their average distance?",
        "Join [[flights]] to [[aircraft]] and [[aircraft_types]] where [[flights.status]] = 'completed'; per [[aircraft_types.model]] return COUNT(*) and AVG([[flights.distance_km]]) rounded to 0; most flights first.",
        "Report completed sector count and mean stage length in km by aircraft type.",
        "Flight distance by model?"),
"M94": ("Which five destination airports received the most completed flights?",
        "Join [[flights]] to [[airports]] on [[flights.destination_airport_id]] where [[flights.status]] = 'completed'; return [[airports.iata_code]] and COUNT(*), top 5 descending.",
        "Identify the top five destination stations by completed flight arrivals.",
        "Top arrival airports?"),
"M95": ("Which five aircraft flew the greatest total distance on completed flights?",
        "Join [[flights]] to [[aircraft]] where [[flights.status]] = 'completed'; return [[aircraft.tail_number]] and SUM([[flights.distance_km]]), top 5 descending.",
        "Rank the top five airframes by cumulative completed flight distance in kilometres.",
        "Planes with most km?"),
"M96": ("What's each airline's average departure delay in minutes on completed flights?",
        "Join [[flights]] to [[aircraft]] and [[airlines]] where [[flights.status]] = 'completed'; return [[airlines.name]] and AVG((julianday([[flights.actual_departure]]) - julianday([[flights.scheduled_departure]])) * 1440) rounded to 1; worst first.",
        "Compare mean departure delay in minutes across airlines for operated flights.",
        "Departure delays by airline?"),
"M97": ("How many flights were cancelled for each aircraft model?",
        "Join [[flights]] to [[aircraft]] and [[aircraft_types]] where [[flights.status]] = 'cancelled'; count per [[aircraft_types.model]]; most first, then model.",
        "Break down flight cancellations across fleet aircraft types.",
        "Cancellations by model?"),
"M98": ("In each origin region, what percentage of completed flights took off more than 15 minutes late?",
        "Join [[flights]] to [[airports]] on [[flights.origin_airport_id]] where [[flights.status]] = 'completed'; per [[airports.region]] count flights and share with departure delay > 15 minutes rounded to 1; highest share first.",
        "Measure late-departure incidence (>15 minutes) across completed flights by origin region.",
        "Late departures by region?"),
"M99": ("How many upcoming scheduled flights does each airline currently have, including airlines with zero?",
        "LEFT JOIN [[airlines]] to [[aircraft]] and [[flights]] with [[flights.status]] = 'scheduled'; return [[airlines.name]] and COUNT([[flights.flight_id]]); most first, then name.",
        "List every carrier's count of currently scheduled future departures, including zero.",
        "Scheduled flights per airline?"),
"M100": ("On routes with at least 30 completed flights, what's the average arrival delay?",
        "Join [[flights]] to [[airports]] twice (origin and destination) for [[flights.status]] = 'completed'; group by route HAVING COUNT(*) >= 30; return codes, count, and AVG arrival delay in minutes rounded to 1; worst delay first.",
        "Evaluate mean arrival delay on high-frequency airport pairs with 30 or more completed sectors.",
        "Slowest busy routes?"),
"M101": ("Which aircraft models have no retired aircraft in the fleet?",
        "Select [[aircraft_types.model]] from [[aircraft_types]] where NOT EXISTS a row in [[aircraft]] with matching type and [[aircraft.status]] = 'retired'; ordered by model.",
        "Identify freighter types with zero retired airframes currently recorded in the fleet.",
        "Models with no retirements?"),
"M102": ("How many completed flights did each aircraft fly in Q4 2025?",
        "Join [[flights]] to [[aircraft]] where [[flights.status]] = 'completed' and [[flights.actual_departure]] >= '2025-10-01' and < '2026-01-01'; count per [[aircraft.tail_number]]; most first, then tail number.",
        "Summarize Q4 2025 operated sector counts by aircraft tail number.",
        "Q4 flights per plane?"),
"M103": ("Which five airports generated the most CO2 emissions in tonnes from fuel uplifts?",
        "Join [[fuel_uplifts]] to [[airports]]; return [[airports.iata_code]] and SUM([[fuel_uplifts.co2_emissions_kg]]) / 1000.0 rounded to 1; top 5 descending.",
        "Identify the top five refueling stations by total CO2 emissions in metric tonnes.",
        "Top CO2 airports?"),
"M104": ("How much did each airline spend on fuel in total?",
        "Join [[fuel_uplifts]] to [[flights]], [[aircraft]] and [[airlines]]; return [[airlines.name]] and SUM([[fuel_uplifts.total_cost_usd]]) rounded to 2; highest first.",
        "Break down total aviation fuel expenditure across carriers.",
        "Fuel spend by airline?"),
"M105": ("What's the average sustainable aviation fuel blend percentage for each aircraft model?",
        "Join [[fuel_uplifts]] to [[flights]], [[aircraft]] and [[aircraft_types]]; return [[aircraft_types.model]] and AVG([[fuel_uplifts.saf_blend_pct]]) rounded to 2; highest first, then model.",
        "Compare average SAF blend percentages achieved across aircraft types.",
        "SAF blend by model?"),
"M106": ("In each region, what share of fuel uplifts were delivered via hydrant rather than truck?",
        "Join [[fuel_uplifts]] to [[airports]]; per [[airports.region]] count uplifts and percent with [[fuel_uplifts.delivery_method]] = 'hydrant' rounded to 1; highest share first.",
        "Analyze hydrant versus truck refueling penetration by geographic region.",
        "Hydrant fuel share by region?"),
"M107": ("Month by month, how many litres of fuel did we buy and how much did it cost?",
        "Group [[fuel_uplifts]] by substr([[fuel_uplifts.uplift_time]], 1, 7); return month, SUM([[fuel_uplifts.quantity_litres]]), and SUM([[fuel_uplifts.total_cost_usd]]) rounded to 2; ordered by month.",
        "Provide a monthly time series of uplifted fuel volume in litres and total spend in USD.",
        "Monthly fuel spend?"),
"M108": ("What's the average Jet A-1 fuel price per litre in each country?",
        "Join [[fuel_uplifts]] to [[airports]] where [[fuel_uplifts.fuel_type]] = 'Jet A-1'; return [[airports.country]] and AVG([[fuel_uplifts.price_usd_per_litre]]) rounded to 4; highest first, then country.",
        "Compare average Jet A-1 unit fuel cost per litre across operating countries.",
        "Jet A-1 price by country?"),
"M109": ("For each aircraft model, how many kilograms of fuel does it burn per 1,000 km flown on average?",
        "Join [[fuel_uplifts]] to [[flights]], [[aircraft]] and [[aircraft_types]]; return [[aircraft_types.model]] and AVG(1000.0 * [[fuel_uplifts.fuel_burned_kg]] / [[flights.distance_km]]) rounded to 1; highest first.",
        "Measure average fuel burn intensity in kg per 1,000 kilometres across fleet types.",
        "Fuel efficiency by model?"),
"M110": ("Which airports had at least 50 fuel uplifts containing sustainable aviation fuel?",
        "Join [[fuel_uplifts]] to [[airports]] where [[fuel_uplifts.saf_blend_pct]] > 0; group by airport HAVING COUNT(*) >= 50; return [[airports.iata_code]] and count, most first.",
        "Identify refueling stations with 50 or more uplifts incorporating a SAF blend.",
        "Busy SAF airports?"),
"M111": ("How many inactive crew members does each airline have, including airlines with zero?",
        "LEFT JOIN [[airlines]] to [[crew_members]] with [[crew_members.is_active]] = 0; return [[airlines.name]] and COUNT([[crew_members.crew_member_id]]); most first, then airline name.",
        "Count inactive crew roster records per airline, retaining carriers with zero.",
        "Inactive crew per airline?"),
"M112": ("For each aircraft model, how many active pilots hold a type rating for it and what's their average flight hours?",
        "Join [[crew_members]] to [[aircraft_types]] on [[crew_members.type_rating_id]] where [[crew_members.is_active]] = 1; return [[aircraft_types.model]], COUNT(*), and AVG([[crew_members.total_flight_hours]]) rounded to 0; highest hours first.",
        "Summarize active pilot headcount and mean career flight hours by aircraft type rating.",
        "Rated pilots by model?"),
"M113": ("For each duty role, how many completed crew assignments were there and how many block hours were credited?",
        "Filter [[crew_assignments]] to [[crew_assignments.assignment_status]] = 'completed'; per [[crew_assignments.duty_role]] return COUNT(*) and SUM([[crew_assignments.block_minutes_credited]]) / 60.0 rounded to 1; highest hours first.",
        "Summarize completed duty count and total credited block hours across crew duty roles.",
        "Block hours by role?"),
"M114": ("Which five crew base airports racked up the highest total per-diem allowance on completed duties?",
        "Join [[crew_assignments]] to [[crew_members]] and [[airports]] on [[crew_members.base_airport_id]] where [[crew_assignments.assignment_status]] = 'completed'; return [[airports.iata_code]] and SUM([[crew_assignments.per_diem_usd]]) rounded to 2; top 5 descending.",
        "Identify the top five crew home bases by cumulative per-diem expenditure on completed assignments.",
        "Top per-diem bases?"),
"M115": ("Which five destination airports required the most crew hotel stays?",
        "Join [[crew_assignments]] to [[flights]] and [[airports]] on [[flights.destination_airport_id]] where [[crew_assignments.hotel_required]] = 1; return [[airports.iata_code]] and COUNT(*); top 5 descending.",
        "Identify the top five arrival stations generating crew layover hotel requirements.",
        "Top hotel airports?"),
"M116": ("What's the average pre-duty rest time in hours for each airline's crew?",
        "Join [[crew_assignments]] to [[crew_members]] and [[airlines]] where [[crew_assignments.rest_minutes_before]] IS NOT NULL; return [[airlines.name]] and AVG([[crew_assignments.rest_minutes_before]] / 60.0) rounded to 2; longest first.",
        "Compare average pre-duty crew rest duration in hours across airlines.",
        "Crew rest by airline?"),
"M117": ("Which crew members have never had a duty requiring a hotel?",
        "Select [[crew_members.employee_number]], [[crew_members.first_name]], and [[crew_members.last_name]] from [[crew_members]] where NOT EXISTS a row in [[crew_assignments]] for that crew member with [[crew_assignments.hotel_required]] = 1; ordered by employee number.",
        "List crew personnel who have never been assigned a duty requiring a layover hotel.",
        "Crew without hotel stays?"),
"M118": ("Across regions, how many completed maintenance jobs took place and how many hours did they last on average?",
        "Join [[maintenance_records]] to [[airports]] where [[maintenance_records.status]] = 'completed'; per [[airports.region]] return COUNT(*) and AVG((julianday([[maintenance_records.end_time]]) - julianday([[maintenance_records.start_time]])) * 24) rounded to 1; longest first.",
        "Compare completed maintenance event count and mean elapsed downtime in hours by station region.",
        "Maintenance duration by region?"),
"M119": ("For each airline, what did completed maintenance cost in total and how many AOG events happened?",
        "Join [[maintenance_records]] to [[aircraft]] and [[airlines]] where [[maintenance_records.status]] = 'completed'; per [[airlines.name]] return SUM([[maintenance_records.parts_cost_usd]] + [[maintenance_records.labor_cost_usd]]) rounded to 2 and count with [[maintenance_records.is_aog]] = 1; highest cost first.",
        "Summarize total completed maintenance expenditure and AOG incident count by carrier.",
        "Maintenance cost and AOG by airline?"),
"M120": ("How many completed maintenance labor hours went into each aircraft model?",
        "Join [[maintenance_records]] to [[aircraft]] and [[aircraft_types]] where [[maintenance_records.status]] = 'completed'; return [[aircraft_types.model]] and SUM([[maintenance_records.labor_hours]]) rounded to 1; most hours first.",
        "Aggregate total maintenance labor hours expended on completed work orders by aircraft type.",
        "Maintenance hours by model?"),
"M121": ("How many deferred maintenance items did each airline rack up across all work orders?",
        "Join [[maintenance_records]] to [[aircraft]] and [[airlines]]; return [[airlines.name]] and SUM([[maintenance_records.deferred_items_count]]); most first, then airline name.",
        "Report cumulative deferred maintenance item counts across each carrier's fleet.",
        "Deferred defects by airline?"),
"M122": ("How many AOG maintenance events happened at each airport?",
        "Join [[maintenance_records]] to [[airports]] where [[maintenance_records.is_aog]] = 1; return [[airports.iata_code]] and COUNT(*); most first, then code.",
        "Rank airport stations by number of unplanned aircraft-on-ground maintenance events.",
        "AOG events by airport?"),
"M123": ("For each customer type, how many customers do we have and how many non-cancelled shipments did they book?",
        "LEFT JOIN [[customers]] to [[shipments]] on [[shipments.customer_id]] = [[customers.customer_id]] and [[shipments.status]] <> 'cancelled'; per [[customers.customer_type]] return COUNT(DISTINCT [[customers.customer_id]]) and COUNT([[shipments.shipment_id]]); most shipments first.",
        "Compare customer account counts and active (non-cancelled) booking volume across business segments.",
        "Customers and bookings by type?"),
"M124": ("For each loyalty tier, what share of shipments were booked as express service?",
        "Join [[shipments]] to [[customers]]; per [[customers.loyalty_tier]] return COUNT(*) and percent with [[shipments.service_level]] = 'express' rounded to 1; highest share first.",
        "Measure express service adoption rate across customer loyalty tiers.",
        "Express share by tier?"),
"M125": ("What's the average declared cargo value per customer type, leaving out cancelled bookings?",
        "Join [[shipments]] to [[customers]] where [[shipments.status]] <> 'cancelled'; return [[customers.customer_type]] and AVG([[shipments.declared_value_usd]]) rounded to 2; highest first.",
        "Compare mean declared value of non-cancelled shipments across customer segments.",
        "Declared value by customer type?"),
"M126": ("Which five origin-destination airport pairs moved the highest delivered chargeable tonnage?",
        "Join [[shipments]] to [[airports]] twice (origin and destination) where [[shipments.status]] = 'delivered'; return codes and SUM([[shipments.chargeable_weight_kg]]) / 1000.0 rounded to 1; top 5 descending.",
        "Identify the top five trade lanes by delivered chargeable cargo tonnage.",
        "Top tonnage lanes?"),
"M127": ("How many active shipments (booked or in transit) belong to customers in each loyalty tier?",
        "Join [[shipments]] to [[customers]] where [[shipments.status]] IN ('booked', 'in_transit'); count per [[customers.loyalty_tier]]; most first, then tier.",
        "Summarize in-flight and booked open shipment counts across customer loyalty tiers.",
        "Open shipments by tier?"),
"M128": ("For each airline, how many cargo legs did it fly and what percentage rode on the main deck?",
        "Join [[flight_cargo]] to [[flights]], [[aircraft]] and [[airlines]] where [[flight_cargo.leg_status]] = 'flown'; per [[airlines.name]] return COUNT(*) and percent with [[flight_cargo.deck]] = 'main' rounded to 1; ordered by airline name.",
        "Analyze flown cargo sector counts and main-deck allocation percentage by carrier.",
        "Main-deck share by airline?"),
"M129": ("Which commodity categories had the most flown cargo legs with a security seal?",
        "Join [[flight_cargo]] to [[shipments]] where [[flight_cargo.leg_status]] = 'flown' and [[flight_cargo.seal_number]] IS NOT NULL; count per [[shipments.commodity_category]]; most first.",
        "Rank commodity categories by number of sealed flown cargo sectors.",
        "Sealed cargo by commodity?"),
"M130": ("How many planned cargo legs are scheduled out of each origin airport?",
        "Join [[flight_cargo]] to [[flights]] and [[airports]] on [[flights.origin_airport_id]] where [[flight_cargo.leg_status]] = 'planned'; count per [[airports.iata_code]]; most first, then code.",
        "List origin stations by number of upcoming planned cargo legs.",
        "Planned cargo by airport?"),
"M131": ("Which five origin airports send out the largest volume of non-cancelled pharmaceuticals cargo?",
        "Join [[shipments]] to [[airports]] on [[shipments.origin_airport_id]] where [[shipments.commodity_category]] = 'pharmaceuticals' and [[shipments.status]] <> 'cancelled'; return [[airports.iata_code]] and SUM([[shipments.total_volume_m3]]) rounded to 1; top 5.",
        "Identify the top five origin stations by non-cancelled pharmaceutical cargo volume in cubic metres.",
        "Top pharma origin airports?"),
"M132": ("How many dangerous-goods shipments came from known shippers versus non-known shippers?",
        "Join [[shipments]] to [[customers]] where [[shipments.is_dangerous_goods]] = 1; count per [[customers.is_known_shipper]]; ordered by flag.",
        "Compare dangerous-goods booking volume between known-shipper and non-known-shipper accounts.",
        "DG cargo by shipper screening?"),
"M133": ("In each loyalty tier, how many customers have never shipped pharmaceuticals?",
        "Filter [[customers]] where NOT EXISTS a row in [[shipments]] for that customer with [[shipments.commodity_category]] = 'pharmaceuticals'; group by [[customers.loyalty_tier]]; ordered by tier.",
        "Count customer accounts with zero pharmaceutical bookings, broken down by loyalty tier.",
        "Non-pharma customers by tier?"),
"M134": ("Which five customers account for the highest delivered chargeable tonnage?",
        "Join [[shipments]] to [[customers]] where [[shipments.status]] = 'delivered'; return [[customers.name]], [[customers.country]], and SUM([[shipments.chargeable_weight_kg]]) / 1000.0 rounded to 1; top 5 descending.",
        "Identify the top five customer accounts by delivered chargeable freight tonnage.",
        "Top customers by tonnage?"),
"M135": ("How many RKN cold-container cargo legs flew on each aircraft model?",
        "Join [[flight_cargo]] to [[flights]], [[aircraft]] and [[aircraft_types]] where [[flight_cargo.uld_type]] = 'RKN'; count per [[aircraft_types.model]]; most first, then model.",
        "Break down RKN temperature-controlled ULD deployments across fleet aircraft models.",
        "RKN containers by plane type?"),
"M136": ("On delivered shipments, how much higher is chargeable weight than actual weight on average for each commodity?",
        "Filter [[shipments]] to [[shipments.status]] = 'delivered'; per [[shipments.commodity_category]] compute AVG([[shipments.chargeable_weight_kg]] - [[shipments.total_weight_kg]]) rounded to 1; largest gap first.",
        "Measure mean volumetric weight uplift (chargeable minus actual weight) by commodity vertical on delivered cargo.",
        "Chargeable vs actual gap?"),
"M137": ("How much total invoice discount did customers in each loyalty tier receive?",
        "Join [[invoices]] to [[shipments]] and [[customers]]; return [[customers.loyalty_tier]] and SUM([[invoices.discount_usd]]) rounded to 2; highest first.",
        "Summarize cumulative billing discounts extended across customer loyalty tiers.",
        "Discounts by tier?"),
"M138": ("For dangerous-goods shipments, how many invoices and what average DG surcharge apply to each DG class?",
        "Join [[invoices]] to [[shipments]] where [[shipments.is_dangerous_goods]] = 1; per [[shipments.dg_class]] return COUNT(*) and AVG([[invoices.dg_surcharge_usd]]) rounded to 2; ordered by class.",
        "Report invoice count and average dangerous-goods surcharge by IATA hazard class.",
        "DG surcharges by class?"),
"M139": ("What percentage of invoices are overdue for each customer type?",
        "Join [[invoices]] to [[shipments]] and [[customers]]; per [[customers.customer_type]] return COUNT(*) and share where [[invoices.status]] <> 'paid' and [[invoices.due_date]] < '2025-12-20' rounded to 1; highest share first.",
        "Calculate overdue invoice delinquency rates as a percentage of total bills by customer segment.",
        "Overdue rate by customer type?"),
"M140": ("For each invoice delivery channel, how many payments came in and what was the average bank charge?",
        "Join [[payments]] to [[invoices]]; per [[invoices.sent_via]] return COUNT(*) and AVG([[payments.bank_charges_usd]]) rounded to 2; highest average first.",
        "Compare payment volume and mean bank transaction fees across invoice transmission channels.",
        "Bank fees by invoice channel?"),
"M141": ("How many payments and how much in bank charges came from each sales region?",
        "Join [[payments]] to [[customers]]; per [[customers.sales_region]] return COUNT(*) and SUM([[payments.bank_charges_usd]]) rounded to 2; highest charges first.",
        "Summarize payment receipts and total bank deductions by commercial sales region.",
        "Bank fees by sales region?"),
"M142": ("In each commodity category, how many invoices have no payment recorded at all?",
        "Join [[invoices]] to [[shipments]] where NOT EXISTS a row in [[payments]] for that invoice; count per [[shipments.commodity_category]]; most first.",
        "Count completely unpaid invoices (zero matching payment rows) across commodity categories.",
        "Uncollected invoices by commodity?"),
"M143": ("Which five customers sent us the most money in reconciled payments?",
        "Join [[payments]] to [[customers]] where [[payments.is_reconciled]] = 1; return [[customers.name]], [[customers.country]], and SUM([[payments.amount_usd]]) rounded to 2; top 5 descending.",
        "Identify the top five customer accounts by total reconciled USD cash receipts.",
        "Top paying customers?"),
"M144": ("For reconciled non-USD payments, how many came in each currency and what's the total original amount?",
        "Filter [[payments]] to [[payments.is_reconciled]] = 1 and [[payments.original_currency]] <> 'USD'; per [[payments.original_currency]] return COUNT(*) and SUM([[payments.original_amount]]) rounded to 2; most payments first.",
        "Summarize reconciled foreign-currency payment volume and total local-currency amounts by currency.",
        "Reconciled FX payments?"),
"M145": ("Month by month, how much did we invoice for express shipments?",
        "Join [[invoices]] to [[shipments]] where [[shipments.service_level]] = 'express'; group by substr([[invoices.issued_date]], 1, 7) and return SUM([[invoices.amount_usd]]) rounded to 2; ordered by month.",
        "Track monthly billed revenue in USD generated by express-service shipments.",
        "Monthly express revenue?"),
"M146": ("Across origin regions, how much did we bill in security and handling fees combined?",
        "Join [[invoices]] to [[shipments]] and [[airports]] on [[shipments.origin_airport_id]]; return [[airports.region]] and SUM([[invoices.security_fee_usd]] + [[invoices.handling_fee_usd]]) rounded to 2; highest first.",
        "Aggregate combined security and ground handling fee billing by shipment origin region.",
        "Security & handling by region?"),
"M147": ("How many incidents occurred at each type of warehouse?",
        "Join [[incidents]] to [[warehouses]]; count per [[warehouses.warehouse_type]]; most first, then warehouse type.",
        "Break down warehouse-related cargo incidents by warehouse facility type.",
        "Incidents by warehouse type?"),
"M148": ("For each airport region, how many incidents were reported there and what share are resolved?",
        "Join [[incidents]] to [[airports]]; per [[airports.region]] return COUNT(*) and percent with [[incidents.resolved]] = 1 rounded to 1; highest share first.",
        "Evaluate incident volume and closure rate across reporting station regions.",
        "Incident closure by region?"),
"M149": ("Which five customers experienced the most incidents on their shipments?",
        "Join [[incidents]] to [[flight_cargo]], [[shipments]] and [[customers]]; return [[customers.name]], [[customers.country]], and COUNT(*); top 5 descending.",
        "Identify the top five customer accounts with the highest number of reported cargo incidents.",
        "Customers with most incidents?"),
"M150": ("For each kind of incident, how many insurance claims were filed and what's the average claimed amount?",
        "Join [[insurance_claims]] to [[incidents]]; per [[incidents.incident_type]] return COUNT(*) and AVG([[insurance_claims.claimed_amount_usd]]) rounded to 2; most claims first.",
        "Summarize cargo insurance claim frequency and mean claimed amount by underlying incident category.",
        "Claims by incident type?"),
"M151": ("How many insurance claims were rejected for each type of customer?",
        "Join [[insurance_claims]] to [[customers]] where [[insurance_claims.status]] = 'rejected'; count per [[customers.customer_type]]; most first, then customer type.",
        "Analyze denied insurance claim counts across customer business segments.",
        "Rejected claims by customer type?"),
"M152": ("For each insurer, how many claims were approved or paid, and what's their total deductible?",
        "Filter [[insurance_claims]] to [[insurance_claims.status]] IN ('approved', 'paid'); per [[insurance_claims.insurer_name]] return COUNT(*) and SUM([[insurance_claims.deductible_usd]]) rounded to 2; most claims first.",
        "Report accepted (approved or paid) claim counts and total deductibles across insurance underwriters.",
        "Accepted claims by insurer?"),
"M153": ("How many held customs declarations are sitting at each warehouse operator's facilities?",
        "Join [[customs_declarations]] to [[warehouses]] where [[customs_declarations.status]] = 'held'; count per [[warehouses.operator_name]]; most first, then operator.",
        "Quantify held customs entries broken down by bonded warehouse operator.",
        "Held customs by handler?"),
"M154": ("Which five customers brought in the highest total import customs value?",
        "Join [[customs_declarations]] to [[shipments]] and [[customers]] where [[customs_declarations.declaration_type]] = 'import'; return [[customers.name]], [[customers.country]], and SUM([[customs_declarations.customs_value_usd]]) rounded to 2; top 5.",
        "Identify the top five importers by cumulative declared customs value in USD.",
        "Top importing customers?"),
"M155": ("For inspected export vs import customs filings, what percentage passed inspection?",
        "Filter [[customs_declarations]] to [[customs_declarations.inspection_required]] = 1; per [[customs_declarations.declaration_type]] return COUNT(*) and percent with [[customs_declarations.inspection_result]] = 'passed' rounded to 1; ordered by type.",
        "Compare customs examination pass rates between export and import declarations.",
        "Customs pass rate by direction?"),
"M156": ("Which commodity categories ran into the most customs inspection discrepancies?",
        "Join [[customs_declarations]] to [[shipments]] where [[customs_declarations.inspection_result]] = 'discrepancy'; count per [[shipments.commodity_category]]; most first.",
        "Rank commodity categories by number of customs inspection discrepancy findings.",
        "Customs discrepancies by commodity?"),
"M157": ("How many final delivery (DLV) scans happened at standard versus high-security warehouses?",
        "Join [[tracking_events]] to [[warehouses]] where [[tracking_events.event_code]] = 'DLV'; count per [[warehouses.security_level]]; ordered by security level.",
        "Break down DLV handover milestone counts by warehouse security tier.",
        "Deliveries by warehouse security?"),
"M158": ("For temperature-monitored cargo, how many probe readings and what average temperature did each commodity get?",
        "Join [[tracking_events]] to [[shipments]] where [[tracking_events.temperature_c]] IS NOT NULL; per [[shipments.commodity_category]] return COUNT(*) and AVG([[tracking_events.temperature_c]]) rounded to 1; ordered by category.",
        "Report telemetry reading counts and mean recorded cargo temperature by commodity vertical.",
        "Cargo temps by commodity?"),
"M159": ("Which five airports logged the most goods-acceptance (RCS) tracking scans?",
        "Join [[tracking_events]] to [[airports]] where [[tracking_events.event_code]] = 'RCS'; return [[airports.iata_code]] and COUNT(*); top 5 descending.",
        "Identify the top five origin stations by RCS warehouse acceptance scan volume.",
        "Top acceptance scan airports?"),
"M160": ("How many departure (DEP) tracking scans were recorded for each airline's flights?",
        "Join [[tracking_events]] to [[flights]], [[aircraft]] and [[airlines]] where [[tracking_events.event_code]] = 'DEP'; count per [[airlines.name]]; most first, then name.",
        "Summarize flight departure tracking milestone volume by operating carrier.",
        "Departure scans per airline?"),
})

TALK_HARD.update({
"H41": ("In each sales region, which customer have we invoiced the most, and how much?",
        "Per [[customers.sales_region]], find the [[customers.name]] with the largest SUM([[invoices.amount_usd]]) (via [[shipments]]; ties: smaller [[customers.customer_id]]) and that sum rounded to 2.",
        "Who is the top revenue account in each sales region?",
        "Best customer per region?"),
"H42": ("What did we spend on fuel each month, and what's the three-month moving average?",
        "Per month of [[fuel_uplifts.uplift_time]], SUM([[fuel_uplifts.total_cost_usd]]) and AVG of that monthly sum over the current and 2 preceding months (window ROWS 2 PRECEDING), both rounded to 2.",
        "Show monthly fuel spend with a rolling three-month average to smooth out the trend.",
        "Fuel cost trend?"),
"H43": ("Which five planes went the longest between two maintenance jobs, and how many days was that?",
        "For completed [[maintenance_records]], use LAG([[maintenance_records.start_time]]) per [[maintenance_records.aircraft_id]] to get gaps in days; return [[aircraft.tail_number]] and the largest gap rounded to 1; top 5.",
        "Which five airframes had the longest interval between consecutive maintenance visits?",
        "Longest without maintenance?"),
"H44": ("In each airline, which captain has logged the most block hours as captain, and how many?",
        "Per [[crew_members.airline_id]], the [[crew_members.employee_number]] with the largest SUM([[crew_assignments.block_minutes_credited]])/60 over completed [[crew_assignments]] with [[crew_assignments.duty_role]] = 'captain' (ties: employee number); return [[airlines.name]], employee number and hours rounded to 1.",
        "Who is the most productive commander at each carrier, measured by credited block hours?",
        "Top captain per airline?"),
"H45": ("Which customers did we invoice more than 1.5 times as much in the second half of 2025 as in the first half?",
        "Per [[customers.name]] (via [[shipments]]), SUM([[invoices.amount_usd]]) for [[invoices.issued_date]] in Jan-Jun and in Jul-Dec 2025, rounded to 2; keep customers where H2 > 1.5 * H1; order by name.",
        "Which accounts grew billed revenue by more than 50% from H1 to H2 2025? Show both halves.",
        "Customers growing fast?"),
"H46": ("Which five customers owe us the most on invoices that aren't fully paid?",
        "For [[invoices]] with [[invoices.status]] in ('unpaid', 'partially_paid'), subtract the SUM([[payments.amount_usd]]) per invoice (0 if none) from [[invoices.amount_usd]]; sum per [[customers.name]] (via [[shipments]]) rounded to 2; top 5.",
        "Which five accounts carry the largest outstanding receivable balance after partial payments?",
        "Who owes us most?"),
"H47": ("For each aircraft model, how many completed flights flew with no cargo at all, and what share is that?",
        "Per [[aircraft_types.model]], count completed [[flights]], those with no row in [[flight_cargo]], and that share in percent rounded to 1; order by model.",
        "What share of operated sectors per fleet type flew empty, without any booked shipment leg?",
        "Empty flights?"),
"H48": ("Which five airports have the most incidents compared with the number of shipments starting there?",
        "Count [[shipments]] per [[shipments.origin_airport_id]] and [[incidents]] per [[incidents.airport_id]] separately, join both to [[airports]]; return [[airports.iata_code]], both counts and 1000 * incidents / shipments rounded to 2; top 5 by the rate.",
        "Which five stations have the worst incident rate per 1,000 originating shipments?",
        "Riskiest airports?"),
"H49": ("Which warehouse operators have a warehouse at every European airport?",
        "Return [[warehouses.operator_name]] whose [[warehouses]] cover every [[airports]] row with [[airports.region]] = 'europe' (COUNT(DISTINCT [[warehouses.airport_id]]) = number of European airports); sorted.",
        "Which handling partners offer full coverage across all our European stations?",
        "Operators everywhere in Europe?"),
"H50": ("For each commodity type, which shipment has the second-highest declared value, and what is it?",
        "Per [[shipments.commodity_category]], rank [[shipments]] by [[shipments.declared_value_usd]] with DENSE_RANK descending and return [[shipments.awb_number]] and value where the rank is 2; order by category.",
        "What is the runner-up shipment by declared value in each commodity vertical?",
        "Second most valuable per category?"),
"H51": ("For each airline, how many completed flights did each aircraft model fly, and what share of the airline's flights is that?",
        "Count completed [[flights]] per [[airlines.name]] and [[aircraft_types.model]]; add 100 * count / SUM(count) OVER (PARTITION BY airline) rounded to 1; order by airline, count descending.",
        "What is each carrier's flying mix by fleet type, as a share of its completed sectors?",
        "Fleet usage mix?"),
"H52": ("What's the median chargeable weight of delivered shipments for each service level?",
        "For [[shipments]] with [[shipments.status]] = 'delivered', compute the median [[shipments.chargeable_weight_kg]] per [[shipments.service_level]] with ROW_NUMBER and COUNT windows (average of the two middle values if even), rounded to 1.",
        "What is the typical (median) chargeable weight per delivered shipment in each product tier?",
        "Typical shipment weight?"),
"H53": ("When customers first shipped with us, which service level did they pick? Count customers per level.",
        "For each [[shipments.customer_id]], take the row with the earliest [[shipments.booking_date]] (ties: smaller [[shipments.shipment_id]]) and count customers per [[shipments.service_level]]; order by service level.",
        "Which product do customers choose for their very first booking? Give the customer count by service level.",
        "First shipment service?"),
"H54": ("After an AOG repair, how many hours does it take before the plane flies again, by airline?",
        "For completed [[maintenance_records]] with [[maintenance_records.is_aog]] = 1, find the MIN([[flights.actual_departure]]) of a completed flight of the same aircraft at or after [[maintenance_records.end_time]]; per [[airlines.name]] count events with such a flight and average the hours between, rounded to 1.",
        "What is our average return-to-service time after aircraft-on-ground events, by carrier?",
        "AOG recovery time?"),
"H55": ("How many customers did we gain each year, and what's the running total?",
        "Group [[customers]] by the year of [[customers.created_date]], count rows, and add SUM(count) OVER (ORDER BY year); order by year.",
        "Show customer acquisition per year with the cumulative account base.",
        "Customer growth?"),
"H56": ("What are the three busiest routes of each airline?",
        "Per [[airlines.name]], count completed [[flights]] per ([[flights.origin_airport_id]], [[flights.destination_airport_id]]) as [[airports.iata_code]] pairs, and keep the top 3 with ROW_NUMBER (ties: origin code, then destination code).",
        "For each carrier, which three directed city pairs carry the most completed flights?",
        "Top routes per airline?"),
"H57": ("Which pilots with at least 20 completed duties are pilot flying less than 35% of the time?",
        "For completed [[crew_assignments]] with [[crew_assignments.duty_role]] in ('captain', 'first_officer'), per [[crew_members.employee_number]] return COUNT(*) and 100 * SUM([[crew_assignments.is_pilot_flying]]) / COUNT(*) rounded to 1; keep COUNT(*) >= 20 and share < 35; order by share, employee number.",
        "Which pilots get too few handling sectors (below 35% pilot flying) given at least 20 completed duties?",
        "Pilots who rarely fly?"),
"H58": ("How do our unpaid invoices age as of 20 December 2025: not due, 1-30, 31-60 and over 60 days late?",
        "For [[invoices]] with [[invoices.status]] <> 'paid', bucket julianday('2025-12-20') - julianday([[invoices.due_date]]) into 'not due', '1-30', '31-60', '61+'; per bucket COUNT(*) and SUM([[invoices.amount_usd]]) rounded to 2, in that order.",
        "Give me the receivables ageing schedule: count and value by days past due.",
        "Invoice ageing?"),
"H59": ("For each airline, which month was the busiest for completed flights?",
        "Per [[airlines.name]], count completed [[flights]] per month of [[flights.actual_departure]] and keep the month with most (ties: earlier month) with its count.",
        "What was each carrier's peak month of operations in 2025?",
        "Peak month per airline?"),
"H60": ("On average, how many crew are on a completed flight, for each aircraft model?",
        "Count [[crew_assignments]] per [[crew_assignments.flight_id]] first, then AVG of that count over completed [[flights]] per [[aircraft_types.model]], rounded to 2.",
        "What is the average crew complement per operated sector by fleet type?",
        "Crew per flight?"),
"H61": ("How much fuel does each aircraft model burn per 100 km?",
        "Over completed [[flights]] joined to [[fuel_uplifts]], [[aircraft]] and [[aircraft_types]]: SUM([[fuel_uplifts.fuel_burned_kg]]) * 100 / SUM([[flights.distance_km]]) per [[aircraft_types.model]], rounded to 1; highest first.",
        "What is the fuel intensity of each fleet type, in kg burned per 100 km flown?",
        "Fuel efficiency?"),
"H62": ("Among customers with at least 30 payments, which five pay late most often?",
        "Join [[payments]] to [[invoices]] and [[customers]]; per [[customers.name]] COUNT(*) and the share with [[payments.payment_date]] > [[invoices.due_date]] in percent rounded to 1; HAVING COUNT(*) >= 30; top 5 by share.",
        "Which five regular payers have the worst payment discipline, by share of late payments?",
        "Late payers?"),
"H63": ("Which captains have flown with at least 11 different first officers?",
        "Self-join [[crew_assignments]] on [[crew_assignments.flight_id]]: captain rows with first-officer rows, both completed; COUNT(DISTINCT first officer) per captain [[crew_members.employee_number]]; keep >= 11; order by count descending, employee number.",
        "Which commanders have the broadest pairing history, with 11 or more different first officers?",
        "Captains with many partners?"),
"H64": ("Which airports have worse average arrival delays than the network as a whole?",
        "Per destination [[airports.iata_code]], AVG(([[flights.actual_arrival]] - [[flights.scheduled_arrival]]) in minutes) over completed [[flights]], rounded to 1; keep airports above the average over all completed flights; worst first.",
        "Which inbound stations underperform the network average on arrival punctuality?",
        "Worst arrival airports?"),
"H65": ("Which five planes fly the most hours per day they're in use?",
        "Per [[aircraft.tail_number]], SUM of completed block hours ([[flights.actual_arrival]] - [[flights.actual_departure]]) divided by COUNT(DISTINCT date([[flights.actual_departure]])), rounded to 2; top 5.",
        "Which five airframes achieve the highest daily utilisation on the days they operate?",
        "Most utilised planes?"),
"H66": ("When both customs clearances go through, how many hours pass between export and import clearance, by import country?",
        "Self-join [[customs_declarations]] on [[customs_declarations.shipment_id]]: cleared export with cleared import; per import [[customs_declarations.customs_country]] COUNT(*) and AVG hours between the two [[customs_declarations.cleared_at]] values, rounded to 1; countries with at least 100; slowest first.",
        "What is the end-to-end customs cycle time, export clearance to import clearance, per destination jurisdiction?",
        "Customs gap by country?"),
"H67": ("For each service level, how long does it take from booking to handing the cargo over, on average and at worst?",
        "Join [[shipments]] to [[tracking_events]] with [[tracking_events.event_code]] = 'DLV'; per [[shipments.service_level]] COUNT(*), AVG and MAX of [[tracking_events.event_time]] - [[shipments.booking_date]] in days, rounded to 2.",
        "What is the booking-to-handover lead time per product tier, average and maximum?",
        "Door-to-door time?"),
"H68": ("For each insurer, how many days after an incident do claims get filed, and what share of claims gets paid?",
        "Join [[insurance_claims]] to [[incidents]]; per [[insurance_claims.insurer_name]] COUNT(*), AVG([[insurance_claims.filed_date]] - [[incidents.reported_at]]) in days rounded to 1, and the share with [[insurance_claims.status]] = 'paid' in percent rounded to 1.",
        "By insurer, how quickly are claims lodged after the incident, and what is the payout rate?",
        "Insurer performance?"),
"H69": ("In each sales region, who are the top two customers by number of shipments (ties count together)?",
        "Per [[customers.sales_region]], DENSE_RANK customers by COUNT of non-cancelled [[shipments]] descending; return region, [[customers.name]], count and rank for ranks 1-2; order by region, rank, name.",
        "Who are the two leading accounts by shipment count in each sales region?",
        "Top customers per region?"),
"H70": ("Which day of the week has the worst departure delays?",
        "Group completed [[flights]] by strftime('%w', [[flights.scheduled_departure]]) as an integer; COUNT(*) and AVG departure delay in minutes rounded to 1; order by weekday.",
        "How does departure punctuality vary by day of the week?",
        "Delays by weekday?"),
"H71": ("For each airline, how many completed flights carried cargo for three or more different customers?",
        "Find [[flight_cargo.flight_id]] values whose legs belong to at least 3 distinct [[shipments.customer_id]]; count those completed [[flights]] per [[airlines.name]]; most first.",
        "How many operated sectors per carrier were consolidated loads serving three or more customers?",
        "Shared flights?"),
"H72": ("If we split customers into five equal groups by revenue, how much does each group bring in and what share is that?",
        "NTILE(5) over customers ordered by SUM([[invoices.amount_usd]]) (via [[shipments]]) descending, ties by customer id; per quintile COUNT(*), SUM rounded to 2 and share of total in percent rounded to 1.",
        "Show revenue concentration by customer quintile: accounts, billed USD and share.",
        "Revenue by customer group?"),
"H73": ("Which airports send out temperature-controlled shipments without having a cold-chain warehouse, and how many?",
        "Join [[shipments]] to [[airports]] on [[shipments.origin_airport_id]]; count rows with [[shipments.is_temperature_controlled]] = 1 at airports with no [[warehouses]] row of [[warehouses.warehouse_type]] = 'cold_chain'; most first.",
        "Where are we originating temperature-sensitive cargo without dedicated cold-chain infrastructure?",
        "Cold chain gaps?"),
"H74": ("How many flights were cancelled because of weather in each month of 2025, including months with none?",
        "Generate months 2025-01 to 2025-12 with a recursive CTE, LEFT JOIN [[flights]] with [[flights.cancellation_reason]] = 'weather' by month of [[flights.scheduled_departure]] and COUNT, giving 0 for empty months.",
        "Give a complete 12-month view of weather-driven cancellations, showing zero months too.",
        "Weather cancellations by month?"),
"H75": ("Which planes flew on three or more days in a row, and what's their longest streak?",
        "Per [[aircraft.tail_number]], find the longest run of consecutive dates of completed [[flights.actual_departure]] (gaps and islands: date minus ROW_NUMBER); keep runs of at least 3; order by run descending, tail number.",
        "Which airframes had the longest unbroken streaks of operating days?",
        "Longest flying streaks?"),
"H76": ("Which customers have an average invoice at least 1.5 times the average for their customer type?",
        "Per customer, AVG([[invoices.amount_usd]]) (via [[shipments]]); compare with AVG of these per [[customers.customer_type]] (window); return [[customers.name]], type and both averages rounded to 2 where the customer is >= 1.5 times the type average; order by type, name.",
        "Which accounts have an average ticket far above their segment norm (1.5x or more)?",
        "Big spenders for their type?"),
"H77": ("For resolved incidents, how many days did they take to close by severity, and what share closed within 30 days?",
        "For [[incidents]] with [[incidents.resolved]] = 1, per [[incidents.severity]] COUNT(*), AVG days from [[incidents.reported_at]] to [[incidents.resolved_at]] rounded to 1, and the share resolved within 30 days in percent rounded to 1.",
        "What is the incident resolution cycle time per severity level, and the 30-day closure rate?",
        "How fast are incidents fixed?"),
"H78": ("For each commodity, which invoiced shipment earned the most per chargeable kilo?",
        "Join [[invoices]] to [[shipments]]; per [[shipments.commodity_category]] the [[shipments.awb_number]] with the highest [[invoices.amount_usd]] / [[shipments.chargeable_weight_kg]] (ties: smaller [[shipments.shipment_id]]), rounded to 2.",
        "Which shipment delivered the best yield per chargeable kg in each commodity vertical?",
        "Best yield per category?"),
"H79": ("In each month of Q4 2025, what share of completed flights did each airline operate?",
        "For completed [[flights]] with [[flights.actual_departure]] from 2025-10-01 to 2025-12-31, count per month and [[airlines.name]] and add 100 * count / SUM(count) OVER (PARTITION BY month) rounded to 1; order by month, count descending, airline.",
        "What was each carrier's monthly share of operated flights during Q4 2025?",
        "Airline share last quarter?"),
"H80": ("For two-leg shipments, how often does the second leg go on a different airline, by first-leg airline?",
        "Self-join [[flight_cargo]] on [[flight_cargo.shipment_id]] (leg 1 and leg 2), map each leg to its airline via [[flights]] and [[aircraft]]; count shipments where the airlines differ, per leg-1 [[airlines.name]]; most first.",
        "How many connecting shipments did each carrier hand over to another airline for the onward leg (interline)?",
        "Interline transfers?"),
"H81": ("Which aircraft logged the most completed flying hours in each airline?",
        "Per [[airlines.name]], use ROW_NUMBER() over SUM((julianday([[flights.actual_arrival]]) - julianday([[flights.actual_departure]])) * 24) for completed [[flights]] by [[aircraft.tail_number]] (ties: smaller tail number); return airline, tail number, hours rounded to 1; ordered by airline.",
        "Identify the highest-utilization airframe by completed block hours within each carrier.",
        "Top plane per airline by hours?"),
"H82": ("From each origin airport, which destination gets the most completed flights?",
        "Group completed [[flights]] by [[flights.origin_airport_id]] and [[flights.destination_airport_id]]; pick the top destination [[airports.iata_code]] per origin with ROW_NUMBER() (ties: destination code); ordered by origin.",
        "Determine the primary destination station by completed frequency for every departure airport.",
        "Top destination per airport?"),
"H83": ("How many completed flights did we run each month, what's the year-to-date running total, and the percentage change vs the month before?",
        "Group completed [[flights]] by month of [[flights.actual_departure]]; return month, COUNT(*), running SUM(flights) OVER (ORDER BY month), and percent change vs LAG(flights) rounded to 1 (NULL first month); ordered by month.",
        "Report monthly operated flight volume alongside cumulative YTD flights and MoM percentage growth.",
        "Monthly flights YTD and MoM?"),
"H84": ("Who are each airline's top two aircraft by total distance flown on completed flights?",
        "Per [[airlines.name]], rank [[aircraft.tail_number]] by SUM([[flights.distance_km]]) on completed [[flights]] with ROW_NUMBER() (ties: tail number); keep ranks 1 and 2; ordered by airline, distance descending.",
        "List the top two airframes per carrier based on cumulative completed distance flown.",
        "Top two planes per airline by km?"),
"H85": ("For each aircraft model, what's the average payload load factor across completed flights carrying cargo?",
        "Pre-aggregate SUM([[shipments.total_weight_kg]]) per [[flight_cargo.flight_id]] on flown legs; join to completed [[flights]], [[aircraft]] and [[aircraft_types]]; per [[aircraft_types.model]] return flight count and AVG(100 * load / [[aircraft_types.max_payload_kg]]) rounded to 1; highest first.",
        "Calculate mean payload weight utilization percentage across operated cargo flights by aircraft type.",
        "Payload utilization by model?"),
"H86": ("Which aircraft models ran completed flights loaded over 70% of their max payload weight, and how many?",
        "Pre-aggregate SUM([[shipments.total_weight_kg]]) per [[flight_cargo.flight_id]] on flown legs; join to completed [[flights]], [[aircraft]] and [[aircraft_types]]; count flights exceeding 0.70 * [[aircraft_types.max_payload_kg]] per [[aircraft_types.model]]; most first.",
        "Count completed sectors per aircraft type operating above 70% maximum payload weight capacity.",
        "Heavy payload flights by model?"),
"H87": ("Which airlines have completed flights into every region in our airport network?",
        "Join completed [[flights]] to [[aircraft]], [[airlines]] and destination [[airports]]; keep [[airlines.name]] where COUNT(DISTINCT [[airports.region]]) equals total distinct regions in [[airports]]; ordered by name.",
        "Identify carriers whose operated route network reaches every geographic region represented in the airport directory.",
        "Airlines flying to every region?"),
"H88": ("At airports with at least 20 aircraft turnarounds, how many hours do planes wait between landing and taking off again on average?",
        "For completed [[flights]], use LAG([[flights.actual_arrival]]) and LAG([[flights.destination_airport_id]]) per [[flights.aircraft_id]] ordered by [[flights.actual_departure]]; keep turns where previous destination equals [[flights.origin_airport_id]]; per [[airports.iata_code]] with >= 20 turns return count and AVG hours rounded to 1; longest first.",
        "Measure average same-station airframe turnaround duration in hours across hubs with at least 20 consecutive turns.",
        "Airport turnaround times?"),
"H89": ("Which origin airports saw worse departure delays in Q4 2025 than in Q1 2025?",
        "For completed [[flights]] by [[flights.actual_departure]], compute Q1 (Jan-Mar) and Q4 (Oct-Dec) AVG departure delay in minutes per origin [[airports.iata_code]]; return airports where Q4 > Q1, rounded to 1; ordered by code.",
        "Flag departure stations whose mean departure delay deteriorated from Q1 2025 to Q4 2025.",
        "Airports with worsening delays?"),
"H90": ("How do cancellation rates compare across aircraft build-year cohorts (before 2010, 2010-2017, and 2018 onward)?",
        "Bucket [[aircraft.year_manufactured]] into 'Before 2010', '2010-2017', '2018+'; join [[flights]] with status in ('completed', 'cancelled'); return cohort, COUNT(DISTINCT [[aircraft.aircraft_id]]), flight count, and percent cancelled rounded to 1; highest rate first.",
        "Evaluate operational cancellation rate across fleet age cohorts.",
        "Cancellations by plane age?"),
"H91": ("For each airline, how many completed flights were followed immediately by the same plane flying straight back on the reverse route?",
        "Use LEAD([[flights.origin_airport_id]]) and LEAD([[flights.destination_airport_id]]) per [[flights.aircraft_id]] ordered by [[flights.actual_departure]] on completed [[flights]]; count rows where next origin = destination and next destination = origin, per [[airlines.name]]; most first.",
        "Count direct out-and-back return rotations per carrier where an airframe's immediately subsequent completed flight reverses the airport pair.",
        "Direct return flights per airline?"),
"H92": ("Within each aircraft model, what's the split of completed flights between scheduled and charter?",
        "Group completed [[flights]] by [[aircraft_types.model]] and [[flights.flight_type]]; return count and 100 * count / SUM(count) OVER (PARTITION BY model) rounded to 1; ordered by model, flight type.",
        "Compute the scheduled versus charter mix share within each fleet aircraft type.",
        "Scheduled vs charter per model?"),
"H93": ("In every month of 2025, how many completed flights departed more than an hour late (including zero months)?",
        "Generate months 2025-01 to 2025-12 with a recursive CTE; LEFT JOIN completed [[flights]] with departure delay > 60 minutes by month of [[flights.actual_departure]] and COUNT; ordered by month.",
        "Produce a complete 12-month series of severe (>60 minute) departure delays for 2025.",
        "Severe delays by month?"),
"H94": ("Which origin airports had more completed departures than the average airport?",
        "Count completed departures per origin [[airports.iata_code]] in a CTE; keep airports strictly above the mean count across those airports; most first.",
        "Identify departure stations generating above-average completed flight volume.",
        "Above-average busy airports?"),
"H95": ("If we split completed flights into four equal distance groups, what's the average distance and arrival delay of each group?",
        "Assign NTILE(4) over completed [[flights]] ordered by [[flights.distance_km]], [[flights.flight_id]]; per quartile return count, AVG([[flights.distance_km]]) rounded to 0, and AVG arrival delay in minutes rounded to 1; ordered by quartile.",
        "Compare completed flight volume, mean stage length, and mean arrival delay across distance quartiles.",
        "Delays by distance quartile?"),
"H96": ("Month by month, how many tonnes of CO2 did fuel uplifts produce, and what's the cumulative total?",
        "Group [[fuel_uplifts]] by month of [[fuel_uplifts.uplift_time]]; return month, SUM([[fuel_uplifts.co2_emissions_kg]]) / 1000.0, and running SUM OVER (ORDER BY month), both rounded to 1; ordered by month.",
        "Track monthly and cumulative year-to-date CO2 emissions in metric tonnes.",
        "Cumulative CO2 by month?"),
"H97": ("In each region, which airport spent the most on fuel uplifts?",
        "Sum [[fuel_uplifts.total_cost_usd]] per [[airports.region]] and [[airports.iata_code]]; pick the top airport per region with ROW_NUMBER() (ties: code), spend rounded to 2; ordered by region.",
        "Identify the highest fuel-spend airport station within each geographic region.",
        "Top fuel airport per region?"),
"H98": ("For each aircraft model, how far does actual fuel burned differ in percent from the model's hourly burn rate multiplied by block hours?",
        "Join [[fuel_uplifts]] to completed [[flights]], [[aircraft]] and [[aircraft_types]]; compute AVG(100 * ([[fuel_uplifts.fuel_burned_kg]] - theo) / theo) where theo = [[aircraft_types.fuel_burn_kg_per_hour]] * actual flight hours, rounded to 1; ordered by model.",
        "Measure mean percentage variance between actual trip fuel burn and theoretical handbook burn by aircraft model.",
        "Actual vs spec fuel burn?"),
"H99": ("How did the average Jet A-1 fuel price per litre change from month to month?",
        "Filter [[fuel_uplifts]] to [[fuel_uplifts.fuel_type]] = 'Jet A-1'; per month of [[fuel_uplifts.uplift_time]] compute AVG([[fuel_uplifts.price_usd_per_litre]]) rounded to 4 and difference vs LAG(avg) rounded to 4; ordered by month.",
        "Report monthly average Jet A-1 fuel prices and month-over-month unit price changes.",
        "Monthly Jet A-1 price change?"),
"H100": ("For each airline, what share of fuel uplifts used sustainable aviation fuel, and what was the average SAF blend when they did?",
        "Join [[fuel_uplifts]] to [[flights]], [[aircraft]] and [[airlines]]; per [[airlines.name]] return uplifts, percent with [[fuel_uplifts.saf_blend_pct]] > 0 rounded to 1, and AVG([[fuel_uplifts.saf_blend_pct]]) where > 0 rounded to 2; ordered by airline.",
        "Compare SAF uplift adoption rate and mean blend concentration when SAF is uplifted across airlines.",
        "Airline SAF adoption and blend?"),
"H101": ("Which airports charge above the network average fuel price per litre?",
        "Compute AVG([[fuel_uplifts.price_usd_per_litre]]) per [[airports.iata_code]]; keep airports exceeding the overall AVG([[fuel_uplifts.price_usd_per_litre]]) across [[fuel_uplifts]], rounded to 4; highest first.",
        "Identify refueling stations with unit fuel costs above the network-wide mean.",
        "Expensive fuel airports?"),
"H102": ("Who is the top fuel supplier by total spend in each airport region?",
        "Sum [[fuel_uplifts.total_cost_usd]] per [[airports.region]] and [[fuel_uplifts.supplier_name]]; use ROW_NUMBER() per region (ties: supplier) to get the #1 supplier and spend rounded to 2; ordered by region.",
        "Determine the leading aviation fuel vendor by spend within every geographic region.",
        "Top fuel vendor per region?"),
"H103": ("For our fuel suppliers, how much did we spend with each, what share is that, and what's the running cumulative share?",
        "Aggregate SUM([[fuel_uplifts.total_cost_usd]]) per [[fuel_uplifts.supplier_name]]; compute share and cumulative share ordered by spend DESC (ties: supplier) using window SUM() OVER, rounded to 2 and 1; highest first.",
        "Produce a Pareto spend breakdown across fuel suppliers showing individual and cumulative revenue shares.",
        "Fuel supplier concentration?"),
"H104": ("In each airline, who is the active crew member with the most career flight hours?",
        "Join active [[crew_members]] ([[crew_members.is_active]] = 1) to [[airlines]]; pick the highest [[crew_members.total_flight_hours]] per airline with ROW_NUMBER() (ties: [[crew_members.employee_number]]); return airline, employee number, names, hours; ordered by airline.",
        "Identify the highest-hour active crew member in each partner airline.",
        "Most experienced crew per airline?"),
"H105": ("For each airline's crew, what share of completed duties with logged rest had less than 24 hours of rest beforehand?",
        "Join completed [[crew_assignments]] (where [[crew_assignments.rest_minutes_before]] IS NOT NULL) to [[crew_members]] and [[airlines]]; compute count and percent with rest < 1440 rounded to 1; highest share first.",
        "Calculate the proportion of completed crew duties preceded by under 24 hours of rest, by airline.",
        "Short crew rest by airline?"),
"H106": ("What is the median credited block minutes on completed crew assignments for each duty role?",
        "Order completed [[crew_assignments]] by [[crew_assignments.block_minutes_credited]], [[crew_assignments.assignment_id]] per [[crew_assignments.duty_role]] with ROW_NUMBER() and COUNT() OVER; average the middle 1 or 2 rows rounded to 1; ordered by role.",
        "Compute the median credited flight block time in minutes per duty role on completed assignments.",
        "Median block minutes by role?"),
"H107": ("Which MRO provider handled the most completed maintenance jobs for each aircraft model?",
        "Count completed [[maintenance_records]] per [[aircraft_types.model]] and [[maintenance_records.mro_provider]]; pick rn = 1 per model via ROW_NUMBER() (ties: provider); ordered by model.",
        "Identify the primary maintenance contractor by completed work-order volume for every fleet aircraft type.",
        "Top MRO per plane type?"),
"H108": ("Which five aircraft have the highest completed maintenance cost per 1,000 career flight hours?",
        "Join completed [[maintenance_records]] to [[aircraft]]; compute SUM([[maintenance_records.parts_cost_usd]] + [[maintenance_records.labor_cost_usd]]) / ([[aircraft.total_flight_hours]] / 1000.0) per [[aircraft.tail_number]], rounded to 2; top 5 descending.",
        "Rank the top five airframes by normalized completed maintenance cost per 1,000 cumulative flight hours.",
        "Costliest planes per flight hour?"),
"H109": ("For each maintenance check type, what's the total completed cost and what share of all maintenance spending is that?",
        "Aggregate count and SUM([[maintenance_records.parts_cost_usd]] + [[maintenance_records.labor_cost_usd]]) per [[maintenance_records.check_type]] for completed jobs; compute 100 * cost / SUM(cost) OVER (), rounded to 2 and 1; highest cost first.",
        "Break down completed maintenance expenditure and total-spend share across check classifications.",
        "Maintenance cost share by check?"),
"H110": ("Side by side for each airline, how much went to completed maintenance versus fuel uplifts?",
        "Pre-aggregate completed [[maintenance_records]] cost per airline in one CTE and [[fuel_uplifts]] cost per airline in a second CTE; join both to [[airlines]]; round both to 2; ordered by airline name.",
        "Compare each carrier's total completed maintenance spend alongside its aviation fuel expenditure without join fan-out.",
        "Airline maintenance vs fuel cost?"),
"H111": ("Month by month in 2025, how many AOG maintenance events started, including months with none?",
        "Generate months 2025-01 to 2025-12 with a recursive CTE; LEFT JOIN [[maintenance_records]] with [[maintenance_records.is_aog]] = 1 on month of [[maintenance_records.start_time]] and COUNT; ordered by month.",
        "Produce a 12-month timeline of unplanned AOG maintenance incidents in 2025, zero-filling empty months.",
        "Monthly AOG events?"),
"H112": ("For each airline, how many active pilots hold a licence expiring before June 2026, and what percentage is that?",
        "Join active pilots ([[crew_members.is_active]] = 1 and rank in ('captain', 'first_officer')) to [[airlines]]; count all active pilots, count with [[crew_members.license_expiry_date]] < '2026-06-01', and percent rounded to 1; highest share first.",
        "Assess upcoming pilot license renewal exposure before June 2026 across partner airlines.",
        "Expiring pilot licences by airline?"),
"H113": ("Which crew members have flown as captain on completed flights into every cargo hub airport?",
        "Join completed [[crew_assignments]] ([[crew_assignments.duty_role]] = 'captain') to [[crew_members]], [[flights]] and hub [[airports]] ([[airports.is_cargo_hub]] = 1); keep [[crew_members.employee_number]] where COUNT(DISTINCT hub) = total hubs; ordered.",
        "Identify captains who have operated completed arrivals at every cargo hub station in the network.",
        "Captains who landed at all hubs?"),
"H114": ("How did completed maintenance spending change from month to month in 2025?",
        "Group completed [[maintenance_records]] in 2025 by month of [[maintenance_records.start_time]]; return month, SUM(parts + labor) rounded to 2, and difference vs LAG(cost) rounded to 2; ordered by month.",
        "Track monthly completed maintenance spend and month-over-month dollar variance throughout 2025.",
        "Monthly maintenance cost change?"),
"H115": ("Within each airline, which crew member worked the most completed block hours?",
        "Sum [[crew_assignments.block_minutes_credited]] / 60.0 per crew member on completed assignments; rank inside each [[crew_members.airline_id]] with ROW_NUMBER() (ties: [[crew_members.employee_number]]); return airline, employee number, names, hours rounded to 1; ordered by airline.",
        "Find the top crew member by completed credited block hours within each carrier.",
        "Top crew by hours per airline?"),
"H116": ("For each loyalty tier, how many open invoices are there and what is the true remaining unpaid balance after subtracting payments?",
        "Pre-aggregate SUM([[payments.amount_usd]]) per [[payments.invoice_id]] in a CTE; LEFT JOIN to open [[invoices]] (unpaid or partially_paid), [[shipments]] and [[customers]]; per [[customers.loyalty_tier]] return count and SUM(amount - COALESCE(paid, 0)) rounded to 2; largest balance first.",
        "Calculate remaining accounts receivable open balance by customer loyalty tier using pre-aggregated payments.",
        "Open balance by loyalty tier?"),
"H117": ("In each sales region, how much was invoiced, how much came back in reconciled payments, and what is the collection percentage?",
        "Pre-aggregate [[invoices]] per customer and reconciled [[payments]] per customer in two CTEs; join to [[customers]]; per [[customers.sales_region]] return total invoiced, total collected (rounded 2) and collection percent (rounded 1); highest rate first.",
        "Compare billed revenue, reconciled cash collections, and net collection efficiency across sales regions.",
        "Collection rate by region?"),
"H118": ("Who are our top 10 revenue customers, and how fast does the cumulative share of all revenue climb across them?",
        "Sum [[invoices.amount_usd]] per customer; rank top 10 with ROW_NUMBER() (ties: [[customers.customer_id]]); compute running cumulative share over all customers rounded to 1; ordered by rank.",
        "Show the top ten billing customers with their individual USD totals and cumulative revenue concentration.",
        "Top 10 customers revenue Pareto?"),
"H119": ("What is the median actual shipment weight on delivered shipments for each customer type?",
        "Join delivered [[shipments]] to [[customers]]; order by [[shipments.total_weight_kg]], [[shipments.shipment_id]] per [[customers.customer_type]] with ROW_NUMBER() and COUNT() OVER; average the middle 1 or 2 rows rounded to 1; ordered by customer type.",
        "Compute the median delivered actual cargo weight in kg across customer segments.",
        "Median shipment weight by type?"),
"H120": ("For each commodity, what share of delivered shipments are charged by volume rather than actual weight, and how does that compare to the overall average?",
        "Compute percent of delivered [[shipments]] where [[shipments.chargeable_weight_kg]] > [[shipments.total_weight_kg]] per [[shipments.commodity_category]] and overall across all delivered shipments; return percent and difference in percentage points rounded to 1; highest share first.",
        "Benchmark commodity-level volumetric rating incidence against the network-wide delivered shipment average.",
        "Volumetric share vs average?"),
"H121": ("On two-leg flown shipments that switched aircraft models between legs, which model pairs happen most often?",
        "Self-join [[flight_cargo]] on [[flight_cargo.shipment_id]] (leg 1 and leg 2, both 'flown'); map both legs to [[aircraft_types.model]] via [[flights]] and [[aircraft]]; keep rows where [[aircraft_types.type_id]] differs and count per model pair; most first.",
        "Quantify gauge-change connections across flown two-leg shipments where onward transport uses a different aircraft type.",
        "Aircraft switches on connections?"),
"H122": ("At which connecting airports do two-leg flown shipments transfer most often, and how long is the average layover?",
        "Self-join [[flight_cargo]] on [[flight_cargo.shipment_id]] (leg 1 and leg 2, both 'flown'); join [[flights]] for both legs where leg 1 destination = leg 2 origin; per connecting [[airports.iata_code]] return count and AVG((julianday(f2 actual departure) - julianday(f1 actual arrival)) * 24) rounded to 1; most first.",
        "Identify primary cargo transshipment hubs and average hub dwell hours between connecting flown flights.",
        "Connection layovers by airport?"),
"H123": ("Which customers have booked non-cancelled cargo across every single commodity category?",
        "Join non-cancelled [[shipments]] to [[customers]]; keep accounts where COUNT(DISTINCT [[shipments.commodity_category]]) equals total distinct categories in [[shipments]]; return [[customers.name]] and [[customers.country]], ordered.",
        "Identify multi-vertical accounts with active or completed bookings spanning all seven commodity categories.",
        "Customers shipping all commodities?"),
"H124": ("Which customers have shipped non-cancelled cargo out of every airport region in the network?",
        "Join non-cancelled [[shipments]] to [[customers]] and origin [[airports]]; keep accounts where COUNT(DISTINCT [[airports.region]]) equals total regions in [[airports]]; return [[customers.name]] and [[customers.country]], ordered.",
        "Identify global accounts whose non-cancelled shipments originate from every geographic region.",
        "Customers using every region?"),
"H125": ("For each airline, how many completed flights had zero cargo booked on them, and what percentage of completed flights is that?",
        "Pre-aggregate [[flight_cargo.flight_id]] counts in [[flight_cargo]]; LEFT JOIN to completed [[flights]], [[aircraft]] and [[airlines]]; per [[airlines.name]] return completed flights, empty flights (no match), and empty share rounded to 1; highest share first.",
        "Calculate the proportion of completed sectors per carrier that flew without any assigned shipment cargo.",
        "Empty flights by airline?"),
"H126": ("In each loyalty tier, how many invoices were paid across multiple instalments (two or more payments)?",
        "Find [[payments.invoice_id]] values with COUNT(*) >= 2 in a CTE; join to [[invoices]], [[shipments]] and [[customers]]; count per [[customers.loyalty_tier]]; most first.",
        "Count split-settlement invoices (settled via two or more separate payments) across loyalty tiers.",
        "Split-paid invoices by tier?"),
"H127": ("On fully paid invoices, do customers in each loyalty tier pay before or after the due date on average, and by how many days?",
        "Pre-aggregate MAX([[payments.payment_date]]) per [[payments.invoice_id]] in a CTE; join to paid [[invoices]], [[shipments]] and [[customers]]; compute AVG(julianday(final_pay) - julianday([[invoices.due_date]])) per [[customers.loyalty_tier]] rounded to 1; ordered by tier.",
        "Measure mean settlement timing variance in days relative to invoice due date across loyalty tiers.",
        "Payment timing vs due date by tier?"),
"H128": ("Which customers ship heavier loads on average than the typical customer in their sales region?",
        "Compute AVG([[shipments.total_weight_kg]]) per customer on non-cancelled shipments; compute AVG of those customer averages per [[customers.sales_region]] using a window; keep customers strictly above their region average, rounded to 1; ordered by region, name.",
        "Identify accounts whose mean shipment weight exceeds their regional peer average of customer means.",
        "Heavy shippers for their region?"),
"H129": ("Month by month in 2025, how many tonnes of cargo were booked and what is the three-month rolling average?",
        "Sum [[shipments.total_weight_kg]] / 1000.0 per month of [[shipments.booking_date]] in 2025 for non-cancelled bookings; add AVG() OVER (ORDER BY month ROWS 2 PRECEDING), both rounded to 1; ordered by month.",
        "Track monthly non-cancelled booked freight tonnage alongside a 3-month rolling trend.",
        "Monthly booked tonnage trend?"),
"H130": ("Within each service level, what are the top three busiest origin-destination lanes by delivered shipments?",
        "Count delivered [[shipments]] per [[shipments.service_level]], origin [[airports.iata_code]] and destination [[airports.iata_code]]; keep rn <= 3 per service level via ROW_NUMBER() (ties: origin, destination); ordered by service level, count descending.",
        "Identify the top three origin-destination pairs by delivered shipment volume within each product service tier.",
        "Top 3 lanes per service tier?"),
"H131": ("For partially paid invoices, how many belong to each customer type and how much unpaid balance remains?",
        "Pre-aggregate SUM([[payments.amount_usd]]) per [[payments.invoice_id]]; LEFT JOIN to [[invoices]] with status 'partially_paid', [[shipments]] and [[customers]]; per [[customers.customer_type]] return count and remaining USD rounded to 2; highest balance first.",
        "Quantify partially settled invoice count and residual receivable balances by customer business segment.",
        "Partial invoice balances?"),
"H132": ("Which customers grew their invoiced spending by at least 25% from the first half of 2025 to the second half?",
        "Compute H1 (Jan-Jun) and H2 (Jul-Dec) SUM([[invoices.amount_usd]]) per customer via [[shipments]] and [[customers]]; keep H1 > 0 and H2 >= 1.25 * H1; return name, country, H1, H2 rounded 2, growth percent rounded 1; fastest growth first.",
        "Identify expanding customer accounts whose billed revenue rose 25% or more between H1 and H2 2025.",
        "Fast-growing accounts H1 to H2?"),
"H133": ("For each foreign payment currency, what percentage gets eaten by bank charges and how does it rank?",
        "Filter [[payments]] to [[payments.original_currency]] <> 'USD'; per currency return count, SUM([[payments.amount_usd]]), SUM([[payments.bank_charges_usd]]) rounded 2, fee percent rounded 2, and RANK() by fee percent descending; ordered by rank, currency.",
        "Rank non-USD payment currencies by bank processing fee rate relative to total USD collected.",
        "FX bank fee rates ranked?"),
"H134": ("For delivered shipments with a DLV scan, how often did we miss the requested delivery date in each service tier?",
        "Join [[shipments]] to [[tracking_events]] with [[tracking_events.event_code]] = 'DLV'; per [[shipments.service_level]] count total, count where substr([[tracking_events.event_time]], 1, 10) > [[shipments.requested_delivery_date]], and on-time percent rounded to 1; ordered by tier.",
        "Evaluate on-time delivery compliance against customer requested dates across service tiers.",
        "On-time delivery by service level?"),
"H135": ("For each commodity category, how much did we invoice versus how much was paid out on insurance claims?",
        "Pre-aggregate [[invoices]] per [[shipments.commodity_category]] in one CTE and paid [[insurance_claims]] per commodity in a second CTE; LEFT JOIN both; round to 2; highest invoiced first.",
        "Compare gross billed revenue against settled paid insurance payouts across cargo verticals without join multiplication.",
        "Revenue vs paid claims by commodity?"),
"H136": ("In each customer type, which customer sent us the most money in reconciled payments?",
        "Sum [[payments.amount_usd]] where [[payments.is_reconciled]] = 1 per customer; use ROW_NUMBER() OVER (PARTITION BY [[customers.customer_type]]) (ties: [[customers.customer_id]]) to pick rank 1, rounded to 2; ordered by customer type.",
        "Identify the leading account by reconciled cash receipts within each customer segment.",
        "Top payer per customer type?"),
"H137": ("Within each commodity category, if we divide non-cancelled shipments into four equal value quartiles, what's the average declared value of each quartile?",
        "Assign NTILE(4) within each [[shipments.commodity_category]] ordered by [[shipments.declared_value_usd]], [[shipments.shipment_id]] for non-cancelled [[shipments]]; per (category, quartile) return count and AVG([[shipments.declared_value_usd]]) rounded to 2.",
        "Profile declared value quartile averages inside every commodity vertical for non-cancelled shipments.",
        "Shipment value quartiles?"),
"H138": ("For each airline, how many completed flights carried both electronics and pharmaceuticals on board together?",
        "Find [[flight_cargo.flight_id]] values carrying both 'electronics' and 'pharmaceuticals' shipments in a CTE; count completed [[flights]] per [[airlines.name]]; most first.",
        "Count operated sectors per carrier transporting both electronics and pharmaceutical consignments on the same flight.",
        "Mixed electronics-pharma flights?"),
"H139": ("On average across loyalty tiers, what percentage of the pre-discount invoice bill consists of surcharges and fees?",
        "Join [[invoices]] to [[shipments]] and [[customers]]; per [[customers.loyalty_tier]] compute AVG(100 * (fuel + security + handling + dg) / (amount + discount)) rounded to 2; ordered by tier.",
        "Measure average surcharge-and-fee share of gross pre-discount invoice charges across loyalty tiers.",
        "Fee share of bill by tier?"),
"H140": ("When an invoice receives multiple payments, how many days typically pass between one payment and the next for each customer type?",
        "Use LAG([[payments.payment_date]]) partitioned by [[payments.invoice_id]] ordered by date, [[payments.payment_id]]; join to [[customers]] where previous date IS NOT NULL; per [[customers.customer_type]] return count and AVG day gap rounded to 1; longest gap first.",
        "Calculate mean interval in days between consecutive instalment receipts on multi-payment invoices by customer type.",
        "Days between instalment payments?"),
"H141": ("Month by month in 2025, how much reconciled cash did we collect and what's the running total (including empty months)?",
        "Generate months 2025-01 to 2025-12 with a recursive CTE; LEFT JOIN reconciled [[payments]] by month of [[payments.payment_date]] using COALESCE(..., 0); add cumulative SUM OVER (ORDER BY month), both rounded to 2; ordered by month.",
        "Report monthly and cumulative 2025 reconciled cash collections across all 12 calendar months.",
        "Monthly reconciled collections YTD?"),
"H142": ("By shipment origin region, what percentage of paid invoices were settled in full on or before their due date?",
        "Pre-aggregate MAX([[payments.payment_date]]) per [[payments.invoice_id]]; join paid [[invoices]] to [[shipments]] and origin [[airports]]; per [[airports.region]] return paid count, count settled <= [[invoices.due_date]], and percent rounded to 1; highest first.",
        "Assess on-time full-settlement performance across shipment originating regions.",
        "On-time paid invoices by region?"),
"H143": ("For each commodity, how many flown legs did it take, how many incidents occurred, and what's the incident rate per 100 flown legs?",
        "Pre-aggregate flown [[flight_cargo]] legs per [[shipments.commodity_category]] in one CTE and incidents on flown legs per commodity in another CTE; LEFT JOIN and compute 100 * incidents / legs rounded to 2; highest rate first.",
        "Compute cargo incident frequency per 100 flown sectors across commodity categories without join distortion.",
        "Incident rate per 100 legs?"),
"H144": ("When export customs is cleared, how often does the destination country hold the shipment's import customs declaration?",
        "Self-join [[customs_declarations]] on [[customs_declarations.shipment_id]] where export is 'cleared' and import exists; per import [[customs_declarations.customs_country]] count shipments, count with import 'held', and percent held rounded to 1; highest rate first.",
        "Measure destination import customs hold rates among shipments with cleared export filings by importing country.",
        "Import hold rate by country?"),
"H145": ("How many hours pass on average from goods acceptance (RCS) to final delivery (DLV) across customer loyalty tiers?",
        "In a CTE compute MIN RCS time and MIN DLV time per [[tracking_events.shipment_id]]; join to [[shipments]] and [[customers]] where both exist; per [[customers.loyalty_tier]] return count and AVG hours rounded to 1; ordered by tier.",
        "Measure average warehouse-to-handover transit cycle time in hours from RCS to DLV across loyalty tiers.",
        "RCS-to-DLV hours by tier?"),
"H146": ("How many temperature-controlled shipments in each commodity experienced at least one tracking reading outside their required temperature range?",
        "Join [[tracking_events]] to [[shipments]] where [[shipments.is_temperature_controlled]] = 1 and [[tracking_events.temperature_c]] is outside [min, max]; COUNT(DISTINCT [[shipments.shipment_id]]) per [[shipments.commodity_category]]; most first.",
        "Count temperature-controlled air waybills per commodity that logged telemetry excursions outside permitted bounds.",
        "Out-of-range temp shipments?"),
"H147": ("On approved or paid claims, what average percentage of the claimed amount did each insurer pay out, and how do insurers rank?",
        "Filter [[insurance_claims]] to status in ('approved', 'paid') and claimed > 0; per [[insurance_claims.insurer_name]] compute count, AVG(100 * approved / claimed) rounded to 1, and RANK() descending; ordered by rank, insurer.",
        "Rank insurance carriers by average claim payout settlement ratio across accepted claims.",
        "Insurer payout ratios ranked?"),
"H148": ("At each warehouse type, how many hours pass between freight check-in (RCF) and pickup notification (NFD) for a shipment at the same warehouse?",
        "Self-join [[tracking_events]] on [[tracking_events.shipment_id]] and [[tracking_events.warehouse_id]] (RCF matched to NFD); join [[warehouses]]; per [[warehouses.warehouse_type]] return count and AVG hours rounded to 2; longest first.",
        "Measure average warehouse processing dwell time between RCF arrival scan and NFD customer notification by facility type.",
        "RCF to NFD time by warehouse type?"),
"H149": ("At airports with at least 50 shipment transfers from flight arrival (ARR) to warehouse check-in (RCF), how long does the transfer take on average?",
        "In two CTEs compute MIN ARR time and MIN RCF time per ([[tracking_events.shipment_id]], [[tracking_events.airport_id]]); join with [[airports]]; HAVING COUNT(*) >= 50; return code, transfers, AVG hours rounded to 2; slowest first.",
        "Evaluate ramp-to-warehouse transfer speed (first ARR scan to first RCF scan) at stations with 50 or more transfers.",
        "Ramp to warehouse time?"),
"H150": ("What share of non-cancelled shipments require a multi-leg connection in each service level?",
        "In a CTE find MAX([[flight_cargo.leg_number]]) per non-cancelled shipment via LEFT JOIN; per [[shipments.service_level]] return total, count with max_leg >= 2, and percent connecting rounded to 1; highest share first.",
        "Measure multi-leg itinerary prevalence across express, standard, and economy product service levels.",
        "Connecting share by tier?"),
"H151": ("For incidents that resulted in a paid insurance claim, how did the total paid claim compare against the initial incident estimate by commodity?",
        "Join paid [[insurance_claims]] to [[incidents]], [[flight_cargo]] and [[shipments]] where [[incidents.claim_amount_usd]] > 0; per [[shipments.commodity_category]] return SUM(incident claim), SUM(approved claim) rounded 2, and ratio percent rounded 1; highest ratio first.",
        "Compare settled insurance payouts against preliminary operational incident estimates across cargo verticals.",
        "Claim recovery vs estimate?"),
"H152": ("For each customs broker, how many filings did they submit, how many were inspected, how many had discrepancies, and what's their discrepancy rate?",
        "Group [[customs_declarations]] by [[customs_declarations.broker_name]]; return COUNT(*), count with [[customs_declarations.inspection_required]] = 1, count with [[customs_declarations.inspection_result]] = 'discrepancy', and 100 * discrepancies / total rounded to 2; worst rate first.",
        "Audit customs brokerage accuracy by comparing inspection rates and discrepancy incidence across brokers.",
        "Broker discrepancy rates?"),
"H153": ("How many warehouse incidents happen per 100 RCS acceptance scans for each warehouse type?",
        "Pre-aggregate RCS counts per warehouse and incidents per warehouse in two CTEs; LEFT JOIN both from [[warehouses]]; sum by [[warehouses.warehouse_type]] and compute 100 * incidents / scans rounded to 2; highest rate first.",
        "Compute normalized warehouse incident rates per 100 goods-acceptance scans across warehouse categories.",
        "Warehouse incidents per 100 scans?"),
"H154": ("Month by month in 2025, how many cleared import declarations were submitted and how many hours did clearance take on average?",
        "Generate months 2025-01 to 2025-12 with a recursive CTE; LEFT JOIN cleared import [[customs_declarations]] on month of [[customs_declarations.submitted_at]]; return month, COUNT, and AVG clearance hours rounded to 2; ordered by month.",
        "Provide a 12-month series tracking cleared import volume and mean customs turnaround duration in hours.",
        "Monthly import clearance speed?"),
"H155": ("When we split paid insurance claims into four quartiles by days to settle, what's the average claimed amount and settlement time in each quartile?",
        "Assign NTILE(4) over paid [[insurance_claims]] ordered by julianday([[insurance_claims.settlement_date]]) - julianday([[insurance_claims.filed_date]]), [[insurance_claims.claim_id]]; per quartile return count, AVG([[insurance_claims.claimed_amount_usd]]) rounded 2, and AVG days rounded 1; ordered by quartile.",
        "Profile paid claim size and cycle duration across settlement-speed quartiles.",
        "Claim size vs settlement speed?"),
"H156": ("Do completed flights that suffered a cargo incident show a worse average departure delay than flights without incidents?",
        "Classify completed [[flights]] via EXISTS on [[flight_cargo]] + [[incidents]] into 'with_incident' vs 'no_incident'; return group, count, and AVG departure delay in minutes rounded to 1; ordered by group.",
        "Compare mean departure delay between completed flights experiencing cargo incidents and incident-free flights.",
        "Delays: flights with vs without incidents?"),
"H157": ("When cargo is weighed on acceptance (RCS), how big is the average absolute weight difference from booked weight at each warehouse operator?",
        "Join RCS [[tracking_events]] to [[warehouses]] and [[shipments]]; per [[warehouses.operator_name]] return COUNT(*) and AVG(ABS([[tracking_events.weight_kg]] - [[shipments.total_weight_kg]])) rounded to 2; largest gap first.",
        "Measure average absolute variance between accepted scale weights and booked weights across ground-handling operators.",
        "Scale weight vs booked gap?"),
"H158": ("In each customs country, which broker cleared the highest total import customs value?",
        "Sum [[customs_declarations.customs_value_usd]] on cleared imports per [[customs_declarations.customs_country]] and [[customs_declarations.broker_name]]; pick rank 1 per country via ROW_NUMBER() (ties: broker), rounded to 2; ordered by country.",
        "Identify the top customs broker by cleared import value within every jurisdiction.",
        "Top import broker per country?"),
"H159": ("For resolved incidents, how often did each root cause end in customer compensation and what was the average claim estimate when it did?",
        "Filter [[incidents]] to [[incidents.resolved]] = 1; per [[incidents.root_cause]] count total, count with [[incidents.corrective_action]] = 'compensated', compensated percent rounded 1, and AVG([[incidents.claim_amount_usd]]) where compensated rounded 2; most compensated first.",
        "Analyze compensation frequency and average claim value on compensated incidents across root causes.",
        "Compensated incidents by cause?"),
"H160": ("Among active accounts with at least 50 non-cancelled shipments, which five customers have the highest incident rate per 100 shipments?",
        "Pre-aggregate non-cancelled shipments >= 50 per customer in one CTE and incidents per customer in another CTE; compute 100 * incidents / shipments rounded to 2; top 5 descending.",
        "Identify the top five high-volume accounts experiencing the highest cargo incident rate per 100 shipments.",
        "Highest incident rate customers?"),
})
