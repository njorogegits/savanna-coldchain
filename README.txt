SAVANNA FRESH FOODS — COLD-CHAIN INTELLIGENCE PROTOTYPE
BIT 2401 Advanced Business Intelligence | Individual Capstone

CONTENTS
- demo.py          Generates simulated cold-room readings, detects alerts,
                   and creates the dashboard.html file.
- test_demo.py     Runs two automated tests of the alert logic.
- dashboard.html   Generated when demo.py is run.
- README.txt       These instructions.

REQUIREMENT
- Windows with Python 3 installed. No third-party Python packages are required.

HOW TO RUN
1. Extract this ZIP file to a folder, for example Desktop\Savanna_Fresh_Prototype.
2. Open that folder in File Explorer.
3. Click the address bar, type cmd, and press Enter.
4. Run:
       python demo.py
   If that command is not recognized, try:
       py demo.py
5. Run the tests:
       python test_demo.py
   Or:
       py test_demo.py
6. Double-click dashboard.html to open the dashboard in your browser.

EXPECTED SIMULATION
- Five simulated cold rooms.
- Two hours of one-minute readings per room.
- Fault in B02 begins at simulated minute 30; alert at minute 40.
- Fault in B04 begins at simulated minute 80; alert at minute 90.
- Assumed alert rule: above 5 degrees Celsius continuously for 10 minutes.

IMPORTANT LIMITATIONS
This is a simulated prototype for academic demonstration. It does not connect to
physical sensors, a message broker, actual phone notifications, or a live data
lakehouse. The 5 °C threshold is an assumption and must be confirmed for each
product type. The dashboard is a locally generated HTML page, not a live Power BI
service. Do not describe simulated results as measured results from Savanna Fresh.
