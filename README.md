# URP-4560-Final
Within this repository is the python script, .atbx, and README for the URP 4560 Final.

Disclosure of AI:
I used Claude to assist in the creation of this Python script. It was used in the instances,
1. I received assistance to pull the data from the Census website using a URL. I struggled to figure out how use the API key in the code to mesh with the URL link.
   "How do I use the API key to access data within the URL" 

2. I kept running into the issue of needing to divide by zero, which I did not initially consider, when running into tracts that did not have renters. I applied the same process for homeowners. 
  "I have tracts with zero renters and owners. I need to correctly represent them on my data table." 

3. I didn't have much experience working with importing shapefiles from a link. I needed help how to take a shapefile and select the Johnson County portion of the entire state that the Census pulled.
   "How do I select just Johnson County as opposed to receiving the entire state data over over the rent price and burden related data sets I have high lighted."

4. I ran into issues downloading the 2009 and 2024 ACS Datasets.
   "I have the data 2009 and 2024 ACS data sets selected, but I have keep running into an error when attempting to download the ACS data for the CSV to base data layers off of for my attribute tables."
   It threw me in circles and somehow ignored me when I copy and pasted in the data set identifying codes, instead trying to download more data than I needed. I am still not entirely sure how I got it to help me find the correct process, I had to reword the same phrases and add the identifying codes in different places of the prompt.

5. The US Census changed their tract layouts between the 2009 and 2024 ACS.
  "The US Census tract layout has changed between 2009 and 2024. The 2024 tract layer file has split 2009's larger tracts into smaller ones. How do I go about taking this change into account when I am trying to demonstrate change between the 2009 and 2024 data results."
  It originally told me to use "intersect", I tried to change it around to different intersection methods and settled on largest overlap to split the tracts.

6. I had the CSV file crash and ruin my attribute tables when trying to represent change between 2009 and 2024 in percentages and dollars. I asked for help and was pointed to UpdateCursor.
   "I need to update the renters/owners burdened and median rent price change to percentages and dollars amounts but I am not sure how to do this without manually editing the attribute table."

7. At the poster presentation, I ran into tracts that threw zero results when they had no data to report when comparing change between 2009 and 2024 on renter/homeowner burden and rent price change.
   "I need to adjust the script to create a layer to for each 2009 to 2024 change map. There are tracts that return <Null> / have no data in the attribute table columns. How can I create layers to represent tracts with no data to report rather than just leave them unrepresented?"
   It decided to tell me how to send a message that said the "No data" tracts, which was not what I wanted. I had to refine my prompt to repeatedly specify that I want a layer to symbolize and place on my maps next to the other tracts, not a message.

Script Instructions:
1. Place the Final_Project_4560.py and URP4560JohnsonCounty.atbx in the same folder before launching ArcGIS Pro.
2. Open the Final_Project_4560.py and look to line 26. An API key is needed from the United States Census Bureau's website to collect data for the project. I will link it here: https://api.census.gov/data/key_signup.html
3. Replace the #ADD YOUR OWN KEY HERE with the API key emailed to you by the Census.
4. Save and run the python script.
5. In ArcGIS Pro, use the Catalog pane to add the URP4560JohnsonCounty.atbx if it is not already present.
6. Click run, there is no need to adjust parameters.
7. Upon completion of running the script, click View Details to see messages regarding population change, tract counts, and the amount of No Data tracts for each map field.
8. Add the layers to the map and symbolize.
