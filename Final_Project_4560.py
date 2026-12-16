# Ryan Walter, rwalter@iastate.edu
# December 16, 2026
# Python 3.13.7
# This final project seeks to automate data collection from the US Census Bureau
# to analyze housing burden in homeowners and renters, and median rent trends.

import os
import csv
import zipfile
import requests
import matplotlib.pyplot as plt
import arcpy

# A list of the necessary census codes that refer to median gross rent, rent as a
# percentage of household income, and homeowner housing expenditure figures to
# determine renter and homeowner burdern, along with median rental prices. 

census_codes = ["B01003_001E", "B25064_001E", "B25070_001E", "B25070_007E",
                "B25070_008E", "B25070_009E", "B25070_010E", "B25070_011E",
                "B25091_001E", "B25091_008E", "B25091_009E", "B25091_010E",
                "B25091_011E", "B25091_012E", "B25091_019E", "B25091_020E",
                "B25091_021E", "B25091_022E", "B25091_023E"]

# You will need to add a Census API key to pull data from the US Census Bureau website.
# Use this link to obtain an API key: https://api.census.gov/data/key_signup.html

census_key = #ADD YOUR OWN KEY HERE

def download_acs(year, place):
    """The Census Data is downloaded using the API key previously mentioned in the code."""
    url = ("https://api.census.gov/data/" + year + "/acs/acs5?get=" +
           ",".join(census_codes) + place + "&key=" + census_key)
    rows = []
    try:
        response = requests.get(url)
        rows = response.json()
    except Exception as error:
        arcpy.AddError("Download failed: " + str(error))
    finally:
        arcpy.AddMessage("Download complete " + year + " data")
    return rows

# Calculating housing burden in renters and homeowners

def calculate_burden(d):
    """Returns the percentage of renters and homeowners paying 30% or more of their
    income on housing related expenses."""

    renters_burdened = (float(d["B25070_007E"]) + float(d["B25070_008E"]) +
                        float(d["B25070_009E"]) + float(d["B25070_010E"]))
    renters_total = float(d["B25070_001E"]) - float(d["B25070_011E"])

    homeowners_burdened = (float(d["B25091_008E"]) + float(d["B25091_009E"]) +
                           float(d["B25091_010E"]) + float(d["B25091_011E"]) +
                           float(d["B25091_019E"]) + float(d["B25091_020E"]) +
                           float(d["B25091_021E"]) + float(d["B25091_022E"]))
    homeowners_total = (float(d["B25091_001E"]) - float(d["B25091_012E"]) -
                        float(d["B25091_023E"]))

# Addressing dividing by zero since some tracts have zero renters/owners

    if renters_total > 0:
        renters_percentage = round(renters_burdened / renters_total * 100, 1)
    else:
        renters_percentage = None

    if homeowners_total > 0:
        homeowners_percentage = round(homeowners_burdened / homeowners_total * 100, 1)
    else: 
        homeowners_percentage = None
    return renters_percentage, homeowners_percentage

def get_median_rent(d, year):
    """This is the median rent in prices adjusted for inflation between the 2005-2009 and
    2020-2024 ACS datasets by being multiplied by 1.4622"""
    rent = float(d["B25064_001E"])
    if rent <= 0:
        return None
    if year == "2009":
        rent = rent * 1.4622
    return round(rent)

def calculate_change(old_value, new_value):
    """This calculates change from the 2005-2009 and 2020-2024 ACS datasets"""
    if old_value is None or new_value is None:
        return None
    else:
        return round(new_value - old_value, 1)

def build_tract_layer(year, zip_url, county_field, id_field, out_name):
    """This downloads tracts and ACS data in Johnson County then fills out renter burden,
    homeowner burden, and median rent."""

# Downloading Kansas shapefiles

    zip_name = zip_url.split("/")[-1]
    zip_path = os.path.join(final_project_folder, zip_name)
    response = requests.get(zip_url)
    with open(zip_path, "wb") as file:
        file.write(response.content)

    zip_file = zipfile.ZipFile(zip_path)
    zip_file.extractall(final_project_folder)
    zip_file.close()

# Selecting Johnson County shapefiles

    shapefile = zip_path.replace(".zip", ".shp")
    result = arcpy.analysis.Select(shapefile, "tracts_temp", county_field + " = '091'")
    result = arcpy.management.Project("tracts_temp", out_name, utm)
    result = arcpy.management.Delete("tracts_temp")

    count = arcpy.management.GetCount(out_name)
    arcpy.AddMessage(year + " tract layer has " + str(count) + " tracts")

# Adding fields to the attribute table

    renters_field = "Renters_Burdened_" + year
    homeowners_field = "Homeowners_Burdened_" + year
    rent_field = "Median_Rent_" + year
    result = arcpy.management.AddField(out_name, renters_field, "DOUBLE")
    result = arcpy.management.AddField(out_name, homeowners_field, "DOUBLE")
    result = arcpy.management.AddField(out_name, rent_field, "DOUBLE")

# Downloading and storing tract data

    rows = download_acs(year, "&for=tract:*&in=state:20&in=county:091")
    tract_data = {}
    for row in rows[1:]:
        data = dict(zip(rows[0], row))
        tract_id = data["state"] + data["county"] + data["tract"]
        tract_data[tract_id] = data

    fields = [id_field, renters_field, homeowners_field, rent_field]
    with arcpy.da.UpdateCursor(out_name, fields) as cursor:
        for row in cursor:
            if row[0] in tract_data:
                data = tract_data[row[0]]
                renters_percentage, homeowners_percentage = calculate_burden(data)
                row[1] = renters_percentage
                row[2] = homeowners_percentage
                row[3] = get_median_rent(data, year)
                cursor.updateRow(row)
    return out_name

# Setting up the project folder

arcpy.env.overwriteOutput = True
final_project_folder = os.path.dirname(os.path.abspath(__file__))
gdb = os.path.join(final_project_folder, "FinalProject.gdb")

if arcpy.Exists(gdb):
    arcpy.AddMessage("GDB already exists")
else:
    result = arcpy.management.CreateFileGDB(final_project_folder, "FinalProject.gdb")
arcpy.env.workspace = gdb

utm = arcpy.SpatialReference(26915)

# Downloading both sets of ACS data

county = "&for=county:091&in=state:20"
results = []

for year in ["2009", "2024"]:
    rows = download_acs(year, county)
    if len(rows) <2:
        arcpy.AddError("No data download for " + year)
        raise SystemExit
    data = dict(zip(rows[0], rows[1]))
    population = int(data["B01003_001E"])
    rent = int(data["B25064_001E"])
    if year == "2009":
        rent = round(rent * 1.4622)
    renters_percentage, homeowners_percentage = calculate_burden(data)
    results.append([year, population, renters_percentage, homeowners_percentage, rent])

# Creating a csv to save results

csv_path = os.path.join(final_project_folder, "Johnson_County_Results.csv")
with open(csv_path, "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Year", "Population", "Percentage_of_Burdened_Renters",
                     "Percentage_of_Burdened_Owners", "Median_Rent"])
    for row in results:
        writer.writerow(row)

# Calculating population growth

old_population = results[0][1]
new_population = results[1][1]
change = round((new_population - old_population) / old_population * 100, 1)

if change >= 10:
    growth = "Fast"
elif change > 0:
    growth = "Slow"
else:
    growth = "Population loss"
arcpy.AddMessage("Population change: " + str(change) + "% - " + growth.upper())

# Creating tract layers that match for both ACS periods

tracts_2009 = build_tract_layer(
    "2009",
    "https://www2.census.gov/geo/tiger/TIGER2010/TRACT/2000/tl_2010_20_tract00.zip",
    "COUNTYFP00", "CTIDFP00", "Johnson_County_Tracts_2009")

tracts_2024 = build_tract_layer(
    "2024",
    "https://www2.census.gov/geo/tiger/TIGER2024/TRACT/tl_2024_20_tract.zip",
    "COUNTYFP", "GEOID", "Johnson_County_Tracts_2024")

desc = arcpy.Describe(tracts_2024)
fields = arcpy.ListFields(tracts_2024)
arcpy.AddMessage("Projection: " + desc.spatialReference.name + ", " +
                 str(len(fields)) + " fields")

# Adjusting 2024 tracts to fit 2009

change_layer = "Change_Johnson_County_Tracts"
result = arcpy.analysis.SpatialJoin(tracts_2024, tracts_2009, change_layer,
                                    "JOIN_ONE_TO_ONE", "KEEP_ALL",
                                    match_option="LARGEST_OVERLAP")

result = arcpy.management.AddField(change_layer, "Renters_Change", "DOUBLE")
result = arcpy.management.AddField(change_layer, "Homeowners_Change", "DOUBLE")
result = arcpy.management.AddField(change_layer, "Rent_Change", "DOUBLE")

# Assigning 2009 and 2024 fields in percentages and rent change in dollars

change_fields = ["Renters_Burdened_2009", "Renters_Burdened_2024",
                 "Homeowners_Burdened_2009", "Homeowners_Burdened_2024",
                 "Median_Rent_2009", "Median_Rent_2024",
                 "Renters_Change", "Homeowners_Change", "Rent_Change"]
with arcpy.da.UpdateCursor(change_layer, change_fields) as cursor:
    for row in cursor:
        row[6] = calculate_change(row[0], row[1])
        row[7] = calculate_change(row[2], row[3])
        row[8] = calculate_change(row[4], row[5])
        cursor.updateRow(row)

arcpy.AddMessage("Change layer created: " + change_layer)

# Addressing tracts with no data

def make_no_data_layer(in_layer, field):
    out_name = "No_Data_" + field
    result = arcpy.analysis.Select(in_layer, out_name, field + " IS NULL")
    result = arcpy.management.AddField(out_name, "Map_Label", "TEXT")
    result = arcpy.management.CalculateField(out_name, "Map_Label", "'No Data'", "PYTHON3")
    count = arcpy.management.GetCount(out_name)
    arcpy.AddMessage(out_name + ": " + str(count) + " tracts with No Data")
    return out_name

no_data_maps = [[tracts_2009, "Median_Rent_2009"],
                [tracts_2009, "Renters_Burdened_2009"],
                [tracts_2009, "Homeowners_Burdened_2009"],
                [tracts_2024, "Median_Rent_2024"],
                [tracts_2024, "Renters_Burdened_2024"],
                [tracts_2024, "Homeowners_Burdened_2024"],
                [change_layer, "Rent_Change"],
                [change_layer, "Renters_Change"],
                [change_layer, "Homeowners_Change"]]

for item in no_data_maps:
    no_data_layer = make_no_data_layer(item[0], item[1])

# Creating bar chart for renter and homeowner burden

labels = ["Renters\n2005-2009", "Renters\n2020-2024",
          "Homeowners\n2005-2009", "Homeowners\n2020-2024"]
values = [results[0][2], results[1][2], results[0][3], results[1][3]]

plt.bar(labels, values)
plt.title("Johnson County, KS Housing Cost Burden")
plt.ylabel("Percentage of Households")
plt.savefig(os.path.join(final_project_folder, "Johnson_County_Burden_Chart.png"))
        

                       
    
