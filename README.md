MINI TOOL HUB
============

This is a small FastAPI project to register tools, execute them, and track execution traces.


SETUP
-----

python -m venv venv  
source venv/bin/activate  
pip install -r requirements.txt  


RUN THE APP
-----------

uvicorn main:app --reload  
Open in browser: http://127.0.0.1:8000  


RUN TESTS
---------

pytest -v  


APIs
----

POST /tools/ -> create tool  
GET /tools/{tool_id} -> get tool  
POST /tools/{tool_id} -> execute tool  
GET /traces/ -> get traces  


NOTES
-----

Data is stored in memory  
Execution is simplified for testing  


AUTHOR
------

Rahul