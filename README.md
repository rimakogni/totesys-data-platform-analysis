# totesys-data-platform-analysis
 Extract, Transform, and Load data from a prepared source into a data lake and warehouse hosted in AWS and perform and visualise analysis

# Structure:
<img width="2827" height="1381" alt="image" src="https://github.com/user-attachments/assets/7dca73f2-f054-4af1-8d0d-2484e283837c" />

- Ingestion Zone
   1. Connect and load TteSys database to sales_order, purchase_orders, payments and with their corresponding dim-tables
   2. python (lambdas) will convert tables into raw data; ingest any new or updated data:
     - load/create marker file:
       - dict:
           - table:
           - last_updated_timestamp: <datetime marker>
           - last_updated_id: <id marker>
      - merge tables
      - load latest/newest and last updated data
      - create csv file in the file name format: <sales_from_<marker>_to_<marker>_updated_<datetime>.csv/parquet>
   3. Use terraform to create lambdas
   4. Use terrafrom to create step functions creating parallel processing
      <img width="669" height="297" alt="image" src="https://github.com/user-attachments/assets/9004e128-dcd6-4bec-b6bd-93613cdeefcd" />
   5. Scheduling the runs creating Eventbridge target the step function for every 12hours a run:
      <img width="1204" height="498" alt="image" src="https://github.com/user-attachments/assets/dfb3a052-da55-4663-b5d5-ba51c888bf88" />
- Processed Zone
   

     
## Sprint 1:
 
