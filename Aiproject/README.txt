AI ROUTE OPTIMIZATION SYSTEM
============================

Run:
  python run.py

Install optional/runtime packages if needed:
  pip install -r requirements.txt

Features:
- Sign In and Sign Up using SQLite
- First registered account automatically becomes Admin
- User Profile and password change
- Logout
- Personal route search history
- Search/filter history
- Delete selected or clear complete history
- Export history to CSV
- Route segment details table
- Save route report as PDF
- Admin user-management panel
- Algorithm recommendation
- Road filters: All Roads, Motorway, Highway, Local Road
- Clean full-screen graph output

Database file:
  database/route_history.db

PDF reports require ReportLab:
  pip install reportlab

NEW REAL-LIFE SMART TRIP FEATURES
---------------------------------
Open SMART TRIP SETTINGS before calculating a route. The project now supports:
- Vehicle profiles: bike, car, bus, truck and electric vehicle
- Shortest, fastest and cheapest trip priorities
- Light, moderate and heavy traffic simulation
- Clear, rain, fog, snow and storm weather effects
- Good, damaged, under-construction and closed-road warnings
- Departure-hour peak/night travel adjustment
- Passenger and luggage load impact on fuel mileage
- One-way and round-trip calculation
- Budget validation
- Motorway/highway toll estimation
- Complete journey time, fuel, toll and total-cost summary
- Up to three alternative routes
- Rest-stop/facility suggestions for long journeys
- Safety and long-trip alerts
- Optional AI algorithm recommendation

Note: Traffic and weather values are simulation inputs for academic use and are not live internet data.

UPDATE - INTERACTIVE REAL-LIFE GUI
----------------------------------
The old plain Complete Journey Summary text report has been replaced with a proper interactive GUI.

New GUI includes:
- Live Distance, Travel Time, Fuel, Toll and Total Cost cards
- Journey Overview tab
- Complete Road Segments table
- Alternative Routes table with estimated cost
- Safety Warnings and Recommended Stops tab
- Vehicle, priority, traffic, weather, road condition, departure time, passengers, luggage and budget controls
- Instant live result updates whenever trip settings change
- Apply & Find Updated Route button to rerun the selected AI algorithm

Run the project using: python run.py

FULL-SCREEN SCROLL FIX:
- Trip Conditions panel now has a working vertical scrollbar and mouse-wheel support.
- Journey Overview tab now scrolls vertically, so lower cards remain accessible.
- F11 toggles true full-screen; Escape exits full-screen.
- Window adapts to smaller laptop displays and Windows scaling.

IMPORTANT SCROLL FIX (verified source change):
- The complete Smart Trip Planner body is now inside one vertical Canvas.
- A clearly visible scrollbar is placed on the far-right side.
- Mouse wheel works over labels, comboboxes, entries, cards and tabs.
- Page Up/Page Down, Home and End keys also scroll the planner.
- This specifically fixes 1366x768 displays and Windows scaling where lower controls were hidden.
