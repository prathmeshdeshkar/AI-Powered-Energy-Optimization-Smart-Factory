
def generate_optimization_recommendations(db, machine):
    from models import EnergyReading

    readings = (
        db.query(EnergyReading)
        .filter(EnergyReading.machine_id == machine.id)
        .order_by(EnergyReading.timestamp.desc())
        .limit(20)
        .all()
    )

    if not readings:
        return [{
            "machine_id": machine.id,
            "machine_name": machine.name,
            "category": "Data Availability",
            "priority": "Low",
            "title": "Insufficient energy data",
            "description": "No energy readings are available for this machine.",
            "suggestion": "Check the machine's sensor connection and data collection."
        }]

    power_values = [
        float(reading.power_kw)
        for reading in readings
        if reading.power_kw is not None
    ]

    if not power_values:
        return []

    average_power = sum(power_values) / len(power_values)
    maximum_power = max(power_values)

    recommendations = []

    if average_power > 15:
        recommendations.append({
            "machine_id": machine.id,
            "machine_name": machine.name,
            "category": "Energy Optimization",
            "priority": "High",
            "title": "High average power consumption",
            "description": (
                f"{machine.name} has an average power consumption "
                f"of {average_power:.2f} kW."
            ),
            "suggestion": (
                "Inspect machine operating conditions, idle energy usage "
                "and motor loading. Compare consumption against its rated load."
            )
        })

    elif average_power > 10:
        recommendations.append({
            "machine_id": machine.id,
            "machine_name": machine.name,
            "category": "Energy Optimization",
            "priority": "Medium",
            "title": "Moderate power consumption",
            "description": (
                f"{machine.name} has an average power consumption "
                f"of {average_power:.2f} kW."
            ),
            "suggestion": (
                "Review operating schedules and identify opportunities "
                "to reduce unnecessary energy consumption."
            )
        })

    if maximum_power > average_power * 1.5:
        recommendations.append({
            "machine_id": machine.id,
            "machine_name": machine.name,
            "category": "Power Stability",
            "priority": "Medium",
            "title": "Unusual power variation",
            "description": (
                f"Peak power reached {maximum_power:.2f} kW, "
                f"significantly above the average of {average_power:.2f} kW."
            ),
            "suggestion": (
                "Investigate sudden load changes, starting current "
                "and operating cycle variations."
            )
        })

    if not recommendations:
        recommendations.append({
            "machine_id": machine.id,
            "machine_name": machine.name,
            "category": "Performance",
            "priority": "Low",
            "title": "Energy consumption within configured thresholds",
            "description": (
                f"Average power consumption is {average_power:.2f} kW."
            ),
            "suggestion": (
                "Continue monitoring energy consumption and review "
                "trends for future optimization opportunities."
            )
        })

    return recommendations
