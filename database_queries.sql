1. Database information
Query 1: Select the project database
USE smart_factory;


Work: Selects your Smart Factory database before executing queries.

Query 2: Display all tables
SHOW TABLES;


Work: Displays all tables in your database. You should see:
- machines
- energy_readings
Query 3: View table structure
DESCRIBE machines;

DESCRIBE energy_readings;


Work: Shows column names, data types, primary keys and other properties.
2. Machine management
Query 4: Display all registered machines
SELECT * FROM machines;


Work: Displays all registered factory machines, their IDs, departments and operating status.

Query 5: Count registered machines
SELECT COUNT(*) AS total_machines
FROM machines;


Work: Counts the number of machines registered in your system.

Query 6: Find machines by department
SELECT *
FROM machines
WHERE department = 'Production';


Work: Displays machines belonging to the Production department.

Query 7: Find running machines
SELECT *
FROM machines
WHERE status = 'Running';


Work: Displays machines currently marked as running.
3. Energy readings
Query 8: Display all energy readings
SELECT * FROM energy_readings;


Work: Displays all stored energy readings.

Query 9: Count total energy readings
SELECT COUNT(*) AS total_readings
FROM energy_readings;


Work: Counts all records stored in the energy readings table.

Query 10: Display the latest 10 readings
SELECT *
FROM energy_readings
ORDER BY timestamp DESC
LIMIT 10;


Work: Displays the 10 most recent readings.

Query 11: Display readings for a specific machine
SELECT *
FROM energy_readings
WHERE machine_id = 1
ORDER BY timestamp DESC;


Work: Displays all energy readings belonging to Motor A.
4. Energy consumption analysis
Query 12: Calculate average, minimum and maximum power
SELECT
    COUNT(*) AS total_readings,
    ROUND(AVG(power_kw), 2) AS average_power,
    ROUND(MIN(power_kw), 2) AS minimum_power,
    ROUND(MAX(power_kw), 2) AS maximum_power
FROM energy_readings
WHERE machine_id = 1;


Work: Analyzes the machines overall power consumption.

Query 13: Calculate total energy consumption
SELECT
    machine_id,
    ROUND(SUM(energy_kwh), 2) AS total_energy_kwh
FROM energy_readings
GROUP BY machine_id;


Work: Calculates the sum of the recorded energy values for each machine.

Note: This assumes each energy_kwh value represents energy consumed during an individual interval, not a cumulative meter reading.

Query 14: Calculate average voltage and current
SELECT
    machine_id,
    ROUND(AVG(voltage), 2) AS average_voltage,
    ROUND(AVG(current), 2) AS average_current
FROM energy_readings
GROUP BY machine_id;


Work: Helps monitor electrical operating conditions.
5. Time-based energy analysis
Query 15: Hourly power consumption
SELECT
    DATE(timestamp) AS reading_date,
    HOUR(timestamp) AS reading_hour,
    COUNT(*) AS readings,
    ROUND(AVG(power_kw), 2) AS average_power
FROM energy_readings
WHERE machine_id = 1
GROUP BY DATE(timestamp), HOUR(timestamp)
ORDER BY reading_date, reading_hour;


Work: Calculates average power consumption for each hour. Useful for identifying peak operating periods.

Query 16: Daily energy consumption
SELECT
    DATE(timestamp) AS reading_date,
    ROUND(SUM(energy_kwh), 2) AS total_energy_kwh
FROM energy_readings
WHERE machine_id = 1
GROUP BY DATE(timestamp)
ORDER BY reading_date;


Work: Summarizes recorded energy consumption by day.

Query 17: Five-minute interval readings
SELECT
    timestamp,
    power_kw,
    energy_kwh
FROM energy_readings
WHERE machine_id = 1
AND DATE(timestamp) = '2026-12-01'
ORDER BY timestamp;


Work: Displays the simulated five-minute readings generated on December 1, 2026.

Query 18: Check first and last readings
SELECT
    COUNT(*) AS total_readings,
    MIN(timestamp) AS first_reading,
    MAX(timestamp) AS last_reading
FROM energy_readings
WHERE machine_id = 1
AND DATE(timestamp) = '2026-12-01';


Work: Verifies the number of generated readings and their timestamp range.
6. Machine performance and comparison
Query 19: Compare power consumption across machines
SELECT
    m.name AS machine_name,
    m.department,
    COUNT(e.id) AS total_readings,
    ROUND(AVG(e.power_kw), 2) AS average_power,
    ROUND(MAX(e.power_kw), 2) AS maximum_power
FROM machines m
LEFT JOIN energy_readings e
    ON m.id = e.machine_id
GROUP BY m.id, m.name, m.department;


Work: Compares machine-level energy performance.

Query 20: Find readings with high power consumption
SELECT
    m.name AS machine_name,
    e.power_kw,
    e.timestamp
FROM energy_readings e
JOIN machines m
    ON e.machine_id = m.id
WHERE e.power_kw > 20
ORDER BY e.power_kw DESC;


Work: Identifies readings above 20 kW. This is an illustrative threshold, not a validated machine safety limit.
7. Data quality checks
Query 21: Find missing values
SELECT
    SUM(voltage IS NULL) AS missing_voltage,
    SUM(current IS NULL) AS missing_current,
    SUM(power_kw IS NULL) AS missing_power,
    SUM(energy_kwh IS NULL) AS missing_energy,
    SUM(timestamp IS NULL) AS missing_timestamp
FROM energy_readings;


Work: Checks whether important energy fields contain missing values.

Query 22: Find duplicate readings
SELECT
    machine_id,
    timestamp,
    COUNT(*) AS duplicate_count
FROM energy_readings
GROUP BY machine_id, timestamp
HAVING COUNT(*) > 1;


Work: Finds records with the same machine ID and timestamp. Identical timestamps do not necessarily mean identical readings, but they are worth investigating.

Query 23: Check invalid power values
SELECT *
FROM energy_readings
WHERE voltage <= 0
   OR current < 0
   OR power_kw < 0
   OR energy_kwh < 0;


Work: Identifies readings with invalid electrical measurements.
8. Most useful queries for your project
These are the five queries I recommend keeping readily available.
Database monitoring
Essential

SELECT COUNT(*) FROM energy_readings;


Machine energy summary
SELECT
    ROUND(AVG(power_kw), 2) AS avg_power,
    ROUND(MAX(power_kw), 2) AS max_power,
    ROUND(MIN(power_kw), 2) AS min_power
FROM energy_readings
WHERE machine_id = 1;


Latest readings
SELECT *
FROM energy_readings
ORDER BY timestamp DESC
LIMIT 10;


Hourly energy analysis
SELECT
    HOUR(timestamp) AS hour,
    ROUND(AVG(power_kw), 2) AS avg_power
FROM energy_readings
WHERE machine_id = 1
GROUP BY HOUR(timestamp)
ORDER BY hour;


Daily energy analysis
SELECT
    DATE(timestamp) AS date,
    ROUND(SUM(energy_kwh), 2) AS energy
FROM energy_readings
WHERE machine_id = 1
GROUP BY DATE(timestamp)
ORDER BY date;