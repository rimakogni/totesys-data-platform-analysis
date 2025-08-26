# totesys-data-platform-analysis
 Extract, Transform, and Load data from a prepared source into a data lake and warehouse hosted in AWS and perform and visualise analysis

# Structure:
<img width="2827" height="1381" alt="image" src="https://github.com/user-attachments/assets/7dca73f2-f054-4af1-8d0d-2484e283837c" />

- Ingestion Zone
   1. Connect and load ToteSys database to sales_order, purchase_orders, payments and with their corresponding dim-tables
   2. python (lambdas) will convert tables into raw data; ingest any new or updated data:
      - load/create marker file:
        - dict:
            - table:
            - last_updated_timestamp: <datetime marker>
            - last_updated_id: <id marker>
            e.g. <img width="1017" height="502" alt="image" src="https://github.com/user-attachments/assets/ea10f6c9-0f31-4b9a-a4cf-e17874b288a1" />
       - merge tables (fact & dim tables)
       - load latest/newest and last updated data
       - create and return **dataframe** for the merged updated/new data
       - also return file name: <sales_from_<marker>_to_<marker>_updated_<datetime>.csv/parquet>
   3. Use terraform to create lambdas
       - upload to their corresponding s3 bucket and folder
   5. Use terrafrom to create step functions creating parallel processing
      <img width="668" height="367" alt="image" src="https://github.com/user-attachments/assets/af855fa8-e726-4215-88ac-dbe7dbf948de" />
      
       OR
      
      <img width="764" height="382" alt="image" src="https://github.com/user-attachments/assets/7b4036fc-d91d-4aca-96e6-b2f08cf65899" />
   7. Scheduling the runs creating Eventbridge target the step function for every 12hours a run:
      <img width="1204" height="498" alt="image" src="https://github.com/user-attachments/assets/dfb3a052-da55-4663-b5d5-ba51c888bf88" />
      
- Processed Zone
   

     
## Sprint 1:
 
