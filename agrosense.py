# AgroSense - Smart Farming Crop Monitoring & Analytics System
# One program, four parts. Uses only Class 11-12 level Python:
# variables, input/output, if/else, loops, lists, tuples, dictionaries, functions, try/except, CSV files.

import csv

# ---------------- DATA STORES (all parts share these) ----------------
farms = {}          # farm_id  -> dictionary of farm details
fields = {}         # field_id -> dictionary of field details
crops = {}          # crop name -> dictionary of crop details
readings = []       # soil sensor readings (list of dictionaries)
weather = []        # weather records
irrigation = []     # irrigation records
fertilizer = []     # fertilizer records

STAGES = ["Seedling", "Vegetative", "Flowering", "Harvesting"]
NUMBER_FIELDS = ["total_area", "area", "ph_min", "ph_max", "t_min", "t_max", "water", "yield_acre",
                 "moisture", "ph", "temp", "n", "p", "k", "humidity", "rain", "wind", "litres",
                 "duration", "qty"]       # columns that must be converted to numbers when loaded from CSV

# Assumed limits (the problem does not give them)
LOW_MOISTURE = 30       # below 30%  -> Low Moisture
HIGH_MOISTURE = 60      # above 60%  -> High Moisture
LOW_NUTRIENT = 20       # N, P or K below 20 -> needs fertilizer


# ---------------- COMMON HELPER FUNCTIONS ----------------
def get_text(prompt):
    """Keep asking until the user types something."""
    while True:
        text = input(prompt).strip()
        if text != "":
            return text
        print("This cannot be empty.")


def get_number(prompt, minimum=None, maximum=None):
    """Keep asking until the user types a valid number inside the allowed range."""
    while True:
        try:
            value = float(input(prompt))
        except ValueError:
            print("Enter a valid number.")
            continue
        if minimum is not None and value < minimum:
            print("Value must be at least", minimum)
        elif maximum is not None and value > maximum:
            print("Value must be at most", maximum)
        else:
            return value


def get_date(prompt):
    """Date must look like YYYY-MM-DD (for example 2026-12-20)."""
    while True:
        date = input(prompt + " (YYYY-MM-DD): ").strip()
        parts = date.split("-")
        if len(parts) == 3 and parts[0].isdigit() and parts[1].isdigit() and parts[2].isdigit():
            if len(parts[0]) == 4 and len(parts[1]) == 2 and len(parts[2]) == 2:
                if 1 <= int(parts[1]) <= 12 and 1 <= int(parts[2]) <= 31:
                    return date
        print("Invalid date.")


def average(numbers):
    if len(numbers) == 0:
        return 0
    return sum(numbers) / len(numbers)


def pick_field():
    """Ask for a Field ID; return it if it exists, otherwise None."""
    field_id = get_text("Field ID: ")
    if field_id not in fields:
        print("Field not found.")
        return None
    return field_id


def find_crop(name):
    """Find a crop ignoring upper/lower case. Returns the stored crop name or None."""
    for crop_name in crops:
        if crop_name.lower() == name.lower():
            return crop_name
    return None


# ================= PART 1 - FARM, FIELD & CROP MANAGEMENT =================
def load_default_crops():
    # (id, name, category, pH min, pH max, temp min, temp max, water litres/acre, yield/acre)
    data = [("C1", "Wheat", "Cereal", 6.0, 7.5, 10, 25, 400, 20),
            ("C2", "Rice", "Cereal", 5.5, 6.5, 20, 35, 1200, 25),
            ("C3", "Maize", "Cereal", 5.8, 7.0, 18, 32, 600, 30),
            ("C4", "Tomato", "Vegetable", 6.0, 6.8, 18, 30, 500, 100),
            ("C5", "Cotton", "Fibre", 5.8, 8.0, 21, 35, 700, 8)]
    for c in data:
        crops[c[1]] = {"crop_id": c[0], "name": c[1], "category": c[2], "ph_min": c[3], "ph_max": c[4],
                       "t_min": c[5], "t_max": c[6], "water": c[7], "yield_acre": c[8]}


def add_farm():
    farm_id = get_text("Farm ID: ")
    if farm_id in farms:
        print("Farm ID already exists.")
        return
    farms[farm_id] = {"farm_id": farm_id,
                      "name": get_text("Farm name: "),
                      "location": get_text("Location: "),
                      "total_area": get_number("Total land area (acres): ", 0.01),
                      "soil": get_text("Soil type: ")}
    print("Farm added.")


def add_field():
    field_id = get_text("Field ID: ")
    if field_id in fields:
        print("Field ID already exists.")
        return
    farm_id = get_text("Farm ID: ")
    if farm_id not in farms:
        print("Farm not found. Add the farm first.")
        return
    area = get_number("Field area (acres): ", 0.01)
    used = 0                                   # area already used by this farm's fields
    for f in fields.values():
        if f["farm_id"] == farm_id:
            used = used + f["area"]
    if used + area > farms[farm_id]["total_area"]:
        print("Fields cannot be bigger than the farm's total land area.")
        return
    crop = find_crop(get_text("Crop name: "))
    if crop is None:
        print("Crop not in crop list. Add the crop first.")
        return
    sowing = get_date("Sowing date")
    harvest = get_date("Expected harvest date")
    if harvest <= sowing:
        print("Harvest date must be after sowing date.")
        return
    fields[field_id] = {"field_id": field_id, "farm_id": farm_id, "area": area, "crop": crop,
                        "sowing": sowing, "harvest": harvest, "stage": "Seedling"}
    print("Field added.")


def show_all():
    print("\nFARMS")
    for f in farms.values():
        print(f["farm_id"], "|", f["name"], "|", f["location"], "|", f["total_area"], "acres |", f["soil"])
    print("\nFIELDS")
    for f in fields.values():
        print(f["field_id"], "| Farm", f["farm_id"], "|", f["area"], "acres |", f["crop"], "|",
              f["sowing"], "to", f["harvest"], "|", f["stage"])


def search_field():
    key = get_text("Enter Field ID or Crop Name: ").lower()
    found = False
    for f in fields.values():
        if f["field_id"].lower() == key or f["crop"].lower() == key:
            print(f)
            found = True
    if not found:
        print("No matching field.")


def update_field():
    field_id = pick_field()
    if field_id is None:
        return
    f = fields[field_id]
    new_crop = input("New crop [" + f["crop"] + "] (press Enter to keep): ").strip()
    if new_crop != "":
        if find_crop(new_crop) is None:
            print("Crop not found - old crop kept.")
        else:
            f["crop"] = find_crop(new_crop)
    new_area = input("New area [" + str(f["area"]) + "] (press Enter to keep): ").strip()
    if new_area != "":
        try:
            f["area"] = float(new_area)
        except ValueError:
            print("Invalid area - old value kept.")
    new_harvest = input("Change harvest date? (y/n): ").strip().lower()
    if new_harvest == "y":
        f["harvest"] = get_date("New harvest date")
    print("Field updated.")


def remove_records(records, field_id):
    for r in records[:]:                       # loop over a copy, remove from the real list
        if r["field_id"] == field_id:
            records.remove(r)


def delete_field():
    field_id = pick_field()
    if field_id is None:
        return
    del fields[field_id]
    remove_records(readings, field_id)         # also delete this field's other records
    remove_records(irrigation, field_id)
    remove_records(fertilizer, field_id)
    print("Field deleted.")


def add_crop():
    name = get_text("Crop name: ").title()
    if find_crop(name) is not None:
        print("Crop already exists.")
        return
    crops[name] = {"crop_id": get_text("Crop ID: "), "name": name,
                   "category": get_text("Category: ").title(),
                   "ph_min": get_number("Ideal pH minimum: ", 0, 14),
                   "ph_max": get_number("Ideal pH maximum: ", 0, 14),
                   "t_min": get_number("Ideal temperature minimum (C): "),
                   "t_max": get_number("Ideal temperature maximum (C): "),
                   "water": get_number("Water requirement (litres per acre per irrigation): ", 0),
                   "yield_acre": get_number("Expected yield per acre: ", 0)}
    print("Crop added.")


def show_crops():
    choice = get_text("1. Show by category   2. Show by growing conditions: ")
    if choice == "1":
        category = get_text("Category: ").lower()
        chosen = []
        for c in crops.values():
            if c["category"].lower() == category:
                chosen.append(c)
    else:
        ph = get_number("Soil pH: ", 0, 14)
        temp = get_number("Temperature (C): ")
        chosen = []
        for c in crops.values():
            if c["ph_min"] <= ph <= c["ph_max"] and c["t_min"] <= temp <= c["t_max"]:
                chosen.append(c)
    for c in chosen:
        print(c["crop_id"], "|", c["name"], "|", c["category"], "| pH", c["ph_min"], "-", c["ph_max"],
              "| Temp", c["t_min"], "-", c["t_max"], "| Water", c["water"], "| Yield/acre", c["yield_acre"])
    if len(chosen) == 0:
        print("No crops found.")


def part1_menu():
    while True:
        print("\n--- PART 1: FARM, FIELD & CROP MANAGEMENT ---")
        print("1. Add farm\n2. Add field\n3. Show farms & fields\n4. Search field")
        print("5. Update field\n6. Delete field\n7. Add crop\n8. Show crops\n0. Back")
        choice = input("Choice: ").strip()
        if choice == "1":
            add_farm()
        elif choice == "2":
            add_field()
        elif choice == "3":
            show_all()
        elif choice == "4":
            search_field()
        elif choice == "5":
            update_field()
        elif choice == "6":
            delete_field()
        elif choice == "7":
            add_crop()
        elif choice == "8":
            show_crops()
        elif choice == "0":
            return
        else:
            print("Invalid choice.")


# ================= PART 2 - CROP MONITORING & RESOURCE MANAGEMENT =================
def add_reading():
    field_id = pick_field()
    if field_id is None:
        return
    readings.append({"reading_id": get_text("Reading ID: "), "field_id": field_id,
                     "date": get_date("Date"),
                     "moisture": get_number("Soil moisture (0-100%): ", 0, 100),
                     "ph": get_number("Soil pH (0-14): ", 0, 14),
                     "temp": get_number("Soil temperature (C): "),
                     "n": get_number("Nitrogen level: ", 0),
                     "p": get_number("Phosphorus level: ", 0),
                     "k": get_number("Potassium level: ", 0)})
    print("Reading saved.")


def add_weather():
    weather.append({"date": get_date("Date"),
                    "temp": get_number("Temperature (C): "),
                    "humidity": get_number("Humidity (0-100%): ", 0, 100),
                    "rain": get_number("Rainfall (mm): ", 0),
                    "wind": get_number("Wind speed (km/h): ", 0)})
    print("Weather saved.")


def latest_reading(field_id):
    best = None
    for r in readings:
        if r["field_id"] == field_id and (best is None or r["date"] > best["date"]):
            best = r
    return best


def latest_weather():
    best = None
    for w in weather:
        if best is None or w["date"] > best["date"]:
            best = w
    return best


def moisture_level(moisture):
    if moisture < LOW_MOISTURE:
        return "Low Moisture"
    elif moisture > HIGH_MOISTURE:
        return "High Moisture"
    else:
        return "Optimal Moisture"


def find_issues(field_id):
    """Compare the latest soil and weather readings with the crop's ideal conditions."""
    crop = crops[fields[field_id]["crop"]]
    r = latest_reading(field_id)
    w = latest_weather()
    if r is None:
        return ["No sensor data - needs monitoring"]
    problems = []
    level = moisture_level(r["moisture"])
    if level == "Low Moisture":
        problems.append("Needs irrigation")
    elif level == "High Moisture":
        problems.append("Excess moisture")
    if r["ph"] < crop["ph_min"] or r["ph"] > crop["ph_max"]:
        problems.append("Soil pH out of range")
    if r["temp"] < crop["t_min"] or r["temp"] > crop["t_max"]:
        problems.append("Soil temperature out of range")
    if min(r["n"], r["p"], r["k"]) < LOW_NUTRIENT:
        problems.append("Needs fertilizer")
    if w is not None and (w["temp"] < crop["t_min"] or w["temp"] > crop["t_max"]):
        problems.append("Weather temperature unsuitable")
    return problems


def health_status(field_id):
    problems = find_issues(field_id)
    if len(problems) == 1 and problems[0].startswith("No sensor"):
        return "Unknown"
    if len(problems) == 0:
        return "Healthy"
    elif len(problems) == 1:
        return "Needs Attention"
    else:
        return "Critical"


def irrigation_advice(field_id):
    r = latest_reading(field_id)
    if r is None:
        return "No readings available"
    level = moisture_level(r["moisture"])
    if level == "Low Moisture":
        litres = crops[fields[field_id]["crop"]]["water"] * fields[field_id]["area"]
        return "Irrigate about " + str(round(litres)) + " litres"
    elif level == "High Moisture":
        return "Do not irrigate; check drainage"
    return "No irrigation needed"


def recommended_actions(field_id):
    problems = find_issues(field_id)
    actions = []
    if "Needs irrigation" in problems:
        actions.append("Irrigate")
    if "Needs fertilizer" in problems:
        actions.append("Apply fertilizer")
    for p in problems:
        if p != "Needs irrigation" and p != "Needs fertilizer":
            actions.append("Further monitoring")
            break
    if len(actions) == 0:
        actions.append("None")
    return actions


def show_range(label, value, minimum, maximum):
    if minimum <= value <= maximum:
        status = "OK"
    else:
        status = "OUT OF RANGE"
    print(label + ":", value, "(ideal", minimum, "-", str(maximum) + ") ->", status)


def monitor_field():
    field_id = pick_field()
    if field_id is None:
        return
    crop = crops[fields[field_id]["crop"]]
    r = latest_reading(field_id)
    print("Health status:", health_status(field_id))
    print("Problems:", find_issues(field_id))
    print("Irrigation advice:", irrigation_advice(field_id))
    if r is not None:
        print("Moisture level:", moisture_level(r["moisture"]))
        show_range("Soil pH", r["ph"], crop["ph_min"], crop["ph_max"])
        show_range("Soil temperature", r["temp"], crop["t_min"], crop["t_max"])


def add_irrigation():
    field_id = pick_field()
    if field_id is None:
        return
    irrigation.append({"irrigation_id": get_text("Irrigation ID: "), "field_id": field_id,
                       "date": get_date("Date"),
                       "litres": get_number("Water quantity (litres): ", 0),
                       "duration": get_number("Duration (minutes): ", 0)})
    print("Irrigation record saved.")


def add_fertilizer():
    field_id = pick_field()
    if field_id is None:
        return
    fertilizer.append({"fertilizer_id": get_text("Fertilizer ID: "), "field_id": field_id,
                       "name": get_text("Fertilizer name: "),
                       "qty": get_number("Quantity used (kg): ", 0),
                       "date": get_date("Application date")})
    print("Fertilizer record saved.")


def show_actions():
    for field_id in fields:
        print(field_id, "(" + fields[field_id]["crop"] + "):", recommended_actions(field_id))


def update_stage():
    field_id = pick_field()
    if field_id is None:
        return
    stage = get_text("New stage " + str(STAGES) + ": ").title()
    if stage in STAGES:
        fields[field_id]["stage"] = stage
        print("Stage updated.")
    else:
        print("Invalid stage.")


def part2_menu():
    while True:
        print("\n--- PART 2: MONITORING & RESOURCES ---")
        print("1. Add soil reading\n2. Add weather\n3. Crop health & irrigation advice")
        print("4. Add irrigation record\n5. Add fertilizer record\n6. Fields needing action")
        print("7. Update growth stage\n0. Back")
        choice = input("Choice: ").strip()
        if choice == "1":
            add_reading()
        elif choice == "2":
            add_weather()
        elif choice == "3":
            monitor_field()
        elif choice == "4":
            add_irrigation()
        elif choice == "5":
            add_fertilizer()
        elif choice == "6":
            show_actions()
        elif choice == "7":
            update_stage()
        elif choice == "0":
            return
        else:
            print("Invalid choice.")


# ================= PART 3 - CROP HEALTH & AGRICULTURAL ANALYTICS =================
def field_water(field_id):
    total = 0
    for i in irrigation:
        if i["field_id"] == field_id:
            total = total + i["litres"]
    return total


def field_fertilizer(field_id):
    total = 0
    for x in fertilizer:
        if x["field_id"] == field_id:
            total = total + x["qty"]
    return total


def estimated_yield(field_id):
    # Estimated Yield = Field Area x Expected Yield per Acre
    return fields[field_id]["area"] * crops[fields[field_id]["crop"]]["yield_acre"]


def field_average(field_id, key):
    values = []
    for r in readings:
        if r["field_id"] == field_id:
            values.append(r[key])
    return average(values)


def moisture_groups():
    low_list, optimal_list, high_list = [], [], []
    for field_id in fields:
        r = latest_reading(field_id)
        if r is not None:
            level = moisture_level(r["moisture"])
            if level == "Low Moisture":
                low_list.append(field_id)
            elif level == "Optimal Moisture":
                optimal_list.append(field_id)
            else:
                high_list.append(field_id)
    print("Low moisture:", low_list)
    print("Optimal moisture:", optimal_list)
    print("High moisture:", high_list)


def show_averages():
    for field_id in fields:
        print(field_id, "- average moisture:", round(field_average(field_id, "moisture"), 1),
              "% | average soil temperature:", round(field_average(field_id, "temp"), 1), "C")


def ph_problem_fields():
    result = []
    for field_id in fields:
        if "Soil pH out of range" in find_issues(field_id):
            result.append(field_id)
    print("Fields with pH outside the crop range:", result)


def top3_fields():
    pairs = []                                  # (yield, field id) tuples
    for field_id in fields:
        pairs.append((estimated_yield(field_id), field_id))
    pairs.sort(reverse=True)                    # biggest yield first
    for i in range(min(3, len(pairs))):
        print(i + 1, "-", pairs[i][1], fields[pairs[i][1]]["crop"], "| yield:", pairs[i][0])


def water_summary():
    pairs = []
    for field_id in fields:
        print(field_id, "- water used:", field_water(field_id), "litres")
        pairs.append((field_water(field_id), field_id))
    if len(pairs) > 0:
        print("Highest water consumption:", max(pairs)[1], "| Lowest:", min(pairs)[1])


def fertilizer_summary():
    for field_id in fields:
        print(field_id, "- fertilizer used:", field_fertilizer(field_id), "kg")


def attention_fields():
    for field_id in fields:
        status = health_status(field_id)
        if status == "Needs Attention" or status == "Critical":
            print(field_id, "(" + fields[field_id]["crop"] + ")", status, "-", find_issues(field_id))


def multiple_problem_fields():
    result = []
    for field_id in fields:
        if len(find_issues(field_id)) >= 2:
            result.append(field_id)
    print("Fields with multiple conditions out of range:", result)


def yield_by_crop():
    totals = {}
    for field_id in fields:
        crop = fields[field_id]["crop"]
        if crop in totals:
            totals[crop] = totals[crop] + estimated_yield(field_id)
        else:
            totals[crop] = estimated_yield(field_id)
    pairs = []
    for crop in totals:
        pairs.append((totals[crop], crop))
    pairs.sort(reverse=True)
    for p in pairs:
        print(p[1], "- estimated yield:", p[0])


def period_summary():
    start = get_date("Start date")
    end = get_date("End date")
    rain_list, temp_list = [], []
    for w in weather:
        if start <= w["date"] <= end:
            rain_list.append(w["rain"])
            temp_list.append(w["temp"])
    if len(rain_list) == 0:
        print("No weather records in that period.")
    else:
        print("Average rainfall:", round(average(rain_list), 1), "mm | Average temperature:",
              round(average(temp_list), 1), "C")


def part3_menu():
    while True:
        print("\n--- PART 3: ANALYTICS ---")
        print("1. Low / optimal / high moisture fields\n2. Average moisture & temperature per field")
        print("3. Fields with pH out of range\n4. Top 3 fields by yield\n5. Water consumption")
        print("6. Fertilizer comparison\n7. Fields needing immediate attention")
        print("8. Yield comparison by crop\n9. Average rainfall & temperature (period)")
        print("10. Fields with multiple problems\n11. Crop-wise productivity\n0. Back")
        choice = input("Choice: ").strip()
        if choice == "1":
            moisture_groups()
        elif choice == "2":
            show_averages()
        elif choice == "3":
            ph_problem_fields()
        elif choice == "4":
            top3_fields()
        elif choice == "5":
            water_summary()
        elif choice == "6":
            fertilizer_summary()
        elif choice == "7":
            attention_fields()
        elif choice == "8":
            yield_by_crop()
        elif choice == "9":
            period_summary()
        elif choice == "10":
            multiple_problem_fields()
        elif choice == "11":
            crop_report()                       # defined in Part 4
        elif choice == "0":
            return
        else:
            print("Invalid choice.")


# ================= PART 4 - REPORTS & DATA MANAGEMENT =================
def save_csv(filename, rows):
    file = open(filename, "w", newline="")
    writer = csv.writer(file)
    if len(rows) > 0:
        writer.writerow(list(rows[0].keys()))           # first row = column names
        for row in rows:
            writer.writerow(list(row.values()))
    file.close()


def load_csv(filename):
    rows = []
    try:
        file = open(filename, "r", newline="")
    except FileNotFoundError:
        return rows                                      # no saved file yet
    data = list(csv.reader(file))
    file.close()
    for line in data[1:]:
        record = {}
        for i in range(len(data[0])):
            column = data[0][i]
            if column in NUMBER_FIELDS:
                record[column] = float(line[i])
            else:
                record[column] = line[i]
        rows.append(record)
    return rows


def save_all():
    save_csv("agro_farms.csv", list(farms.values()))
    save_csv("agro_fields.csv", list(fields.values()))
    save_csv("agro_crops.csv", list(crops.values()))
    save_csv("agro_readings.csv", readings)
    save_csv("agro_weather.csv", weather)
    save_csv("agro_irrigation.csv", irrigation)
    save_csv("agro_fertilizer.csv", fertilizer)
    print("All data saved in CSV files.")


def fill_list(target, filename):
    rows = load_csv(filename)
    if len(rows) > 0:
        target.clear()
        for r in rows:
            target.append(r)


def fill_dict(target, filename, key):
    rows = load_csv(filename)
    if len(rows) > 0:
        target.clear()
        for r in rows:
            target[r[key]] = r


def load_all():
    try:
        fill_dict(farms, "agro_farms.csv", "farm_id")
        fill_dict(fields, "agro_fields.csv", "field_id")
        fill_dict(crops, "agro_crops.csv", "name")
        fill_list(readings, "agro_readings.csv")
        fill_list(weather, "agro_weather.csv")
        fill_list(irrigation, "agro_irrigation.csv")
        fill_list(fertilizer, "agro_fertilizer.csv")
    except (ValueError, KeyError, IndexError):
        print("A saved file is damaged or incomplete.")


def field_report():
    field_id = pick_field()
    if field_id is None:
        return
    f = fields[field_id]
    farm = {"name": "?", "location": "?", "soil": "?"}
    if f["farm_id"] in farms:
        farm = farms[f["farm_id"]]
    crop = crops[f["crop"]]
    print("\n===== FIELD REPORT:", field_id, "=====")
    print("Farm:", farm["name"], "|", farm["location"], "| Soil:", farm["soil"])
    print("Field:", f["area"], "acres | Stage:", f["stage"], "| Sowing:", f["sowing"], "| Harvest:", f["harvest"])
    print("Crop:", crop["name"], "(" + crop["category"] + ") | pH", crop["ph_min"], "-", crop["ph_max"],
          "| Temp", crop["t_min"], "-", crop["t_max"], "| Water", crop["water"], "| Yield/acre", crop["yield_acre"])
    print("Latest soil reading:", latest_reading(field_id))
    print("Latest weather:", latest_weather())
    print("Crop health status:", health_status(field_id))
    print("Irrigation history:")
    for i in irrigation:
        if i["field_id"] == field_id:
            print("   ", i["date"], "-", i["litres"], "litres,", i["duration"], "minutes")
    print("Fertilizer usage:")
    for x in fertilizer:
        if x["field_id"] == field_id:
            print("   ", x["date"], "-", x["name"], x["qty"], "kg")
    print("Estimated yield:", estimated_yield(field_id))
    print("Recommended actions:", recommended_actions(field_id), "|", irrigation_advice(field_id))


def daily_report():
    monitored, irrigate_list, unsuitable = [], [], []
    moisture_list, temp_list, water_total = [], [], 0
    for field_id in fields:
        r = latest_reading(field_id)
        if r is not None:
            monitored.append(field_id)
            moisture_list.append(r["moisture"])
            temp_list.append(r["temp"])
            problems = find_issues(field_id)
            if "Needs irrigation" in problems:
                irrigate_list.append(field_id)
            if "Soil pH out of range" in problems or "Soil temperature out of range" in problems:
                unsuitable.append(field_id)
        water_total = water_total + field_water(field_id)
    print("\n===== DAILY MONITORING REPORT =====")
    print("Total fields monitored:", len(monitored))
    print("Fields requiring irrigation:", irrigate_list)
    print("Fields with unsuitable soil conditions:", unsuitable)
    print("Average soil moisture:", round(average(moisture_list), 1), "%")
    print("Average temperature:", round(average(temp_list), 1), "C")
    print("Total water consumption:", water_total, "litres")


def crop_report():
    print("\n===== CROP-WISE PRODUCTIVITY REPORT =====")
    done = []
    for field_id in fields:
        crop = fields[field_id]["crop"]
        if crop in done:
            continue
        done.append(crop)
        area, count, fert, total_yield, moisture_list = 0, 0, 0, 0, []
        for other in fields:
            if fields[other]["crop"] == crop:
                area = area + fields[other]["area"]
                count = count + 1
                fert = fert + field_fertilizer(other)
                total_yield = total_yield + estimated_yield(other)
                for r in readings:
                    if r["field_id"] == other:
                        moisture_list.append(r["moisture"])
        print(crop, "| Area:", area, "acres | Fields:", count, "| Avg moisture:",
              round(average(moisture_list), 1), "% | Fertilizer:", fert, "kg | Est. yield:", total_yield)


def farm_report():
    area, water_total, fert_total, yield_list, attention, crop_names = 0, 0, 0, [], 0, []
    for field_id in fields:
        area = area + fields[field_id]["area"]
        water_total = water_total + field_water(field_id)
        fert_total = fert_total + field_fertilizer(field_id)
        yield_list.append(estimated_yield(field_id))
        if fields[field_id]["crop"] not in crop_names:
            crop_names.append(fields[field_id]["crop"])
        if health_status(field_id) == "Needs Attention" or health_status(field_id) == "Critical":
            attention = attention + 1
    print("\n===== OVERALL FARM PERFORMANCE REPORT =====")
    print("Total farms:", len(farms))
    print("Total cultivated area:", area, "acres")
    print("Total fields:", len(fields))
    print("Crops cultivated:", len(crop_names))
    print("Total water consumption:", water_total, "litres")
    print("Total fertilizer consumption:", fert_total, "kg")
    print("Average estimated yield:", round(average(yield_list), 1))
    print("Fields requiring attention:", attention)


def part4_menu():
    while True:
        print("\n--- PART 4: REPORTS & DATA ---")
        print("1. Save data\n2. Load data\n3. Individual field report\n4. Daily monitoring report")
        print("5. Crop-wise productivity report\n6. Overall farm performance report\n0. Back")
        choice = input("Choice: ").strip()
        if choice == "1":
            save_all()
        elif choice == "2":
            load_all()
        elif choice == "3":
            field_report()
        elif choice == "4":
            daily_report()
        elif choice == "5":
            crop_report()
        elif choice == "6":
            farm_report()
        elif choice == "0":
            return
        else:
            print("Invalid choice.")


# ---------------- SAMPLE DATA (for quick demonstration) ----------------
def load_sample():
    farms.clear()
    fields.clear()
    readings.clear()
    weather.clear()
    irrigation.clear()
    fertilizer.clear()
    farms["F1"] = {"farm_id": "F1", "name": "Green Valley", "location": "Mysuru",
                   "total_area": 20.0, "soil": "Loamy"}
    field_data = [("FL1", "Wheat", 5.0), ("FL2", "Rice", 3.0), ("FL3", "Tomato", 2.0), ("FL4", "Maize", 4.0)]
    for d in field_data:
        fields[d[0]] = {"field_id": d[0], "farm_id": "F1", "area": d[2], "crop": d[1],
                        "sowing": "2026-11-01", "harvest": "2027-03-01", "stage": "Vegetative"}
    # (field, moisture, pH, soil temp, N, P, K)
    reading_data = [("FL1", 25, 6.5, 18, 30, 30, 30), ("FL2", 45, 5.0, 25, 10, 30, 30),
                    ("FL3", 40, 6.4, 22, 40, 40, 40), ("FL4", 65, 6.5, 20, 25, 25, 25)]
    number = 1
    for d in reading_data:
        readings.append({"reading_id": "R" + str(number), "field_id": d[0], "date": "2026-12-20",
                         "moisture": d[1], "ph": d[2], "temp": d[3], "n": d[4], "p": d[5], "k": d[6]})
        number = number + 1
    weather_data = [("2026-12-18", 22, 0), ("2026-12-19", 24, 5), ("2026-12-20", 26, 10)]
    for d in weather_data:
        weather.append({"date": d[0], "temp": d[1], "humidity": 60, "rain": d[2], "wind": 10})
    irrigation.append({"irrigation_id": "I1", "field_id": "FL1", "date": "2026-12-15", "litres": 2000, "duration": 60})
    irrigation.append({"irrigation_id": "I2", "field_id": "FL2", "date": "2026-12-16", "litres": 3600, "duration": 90})
    fertilizer.append({"fertilizer_id": "X1", "field_id": "FL1", "name": "Urea", "qty": 15, "date": "2026-12-10"})
    fertilizer.append({"fertilizer_id": "X2", "field_id": "FL2", "name": "DAP", "qty": 10, "date": "2026-12-11"})
    print("Sample data loaded.")


# ---------------- MAIN MENU (joins all four parts) ----------------
def main():
    load_default_crops()
    load_all()                                  # read previously saved data at start
    while True:
        print("\n===== AGROSENSE SMART FARMING SYSTEM =====")
        print("1. Farm, Field & Crop Management")
        print("2. Crop Monitoring & Resources")
        print("3. Health & Analytics")
        print("4. Reports & Data")
        print("5. Load sample data")
        print("0. Save & Exit")
        choice = input("Choice: ").strip()
        if choice == "1":
            part1_menu()
        elif choice == "2":
            part2_menu()
        elif choice == "3":
            part3_menu()
        elif choice == "4":
            part4_menu()
        elif choice == "5":
            load_sample()
        elif choice == "0":
            save_all()
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


main()