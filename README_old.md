# totesys-data-platform-analysis
 Extract, Transform, and Load data from a prepared source into a data lake and warehouse hosted in AWS and perform and visualise analysis

# Structure:
<img width="2827" height="1381" alt="image" src="https://github.com/user-attachments/assets/7dca73f2-f054-4af1-8d0d-2484e283837c" />

- Ingestion Zone
   1. Connect and load ToteSys database to sales_order, purchase_orders, payments and with their corresponding dim-tables
   2. Create Secret in Secret Manager for credentials and boto3 load and connect the ToteSys Database
   3. python (lambdas) will convert tables into raw data; ingest any new or updated data:
      - load/create marker file:
        - dict:
            - table:
            - last_updated_timestamp: <datetime marker>
            - last_updated_id: <id marker>
            e.g. <img width="1017" height="502" alt="image" src="https://github.com/user-attachments/assets/ea10f6c9-0f31-4b9a-a4cf-e17874b288a1" />
       - just simply ingesting table infor (fact & dim tables)
       - load latest/newest and last updated data
       - create and return **dataframe** for the merged updated/new data
       - create marker:
          - updated_at uses UTC time per table
          - store & retrieve marker in **DynamoDB** (etl_control)
          - marker.json as dict:
             - table_name: str
             - last_marker: UTC
             - last_run_status: Bool
             - total_length: INT
             - last_updated: UTC
             - latest_created_at: UTC
             - latest_sales_order_id (payment_id or purchase_order_id): INT
             - calling marker:
                 ```python
                    import boto3
                    from datetime import datetime
                    
                    dynamodb = boto3.resource('dynamodb')
                    table = dynamodb.Table('etl_marker_tracking') # table name created in DynamoDB
                    
                    def get_marker(table_name): # depends on Loading
                        response = table.get_item(Key={'table_name': table_name})
                        return response.get('Item')
                    
                    def update_marker(table_name, last_marker, status, total_length, latest_created_at, latest_sales_order_id):
                        now = datetime.utcnow().isoformat()
                        table.put_item(Item={
                            'table_name': table_name,
                            'last_marker': last_marker,
                            'last_run_status': status,
                            'total_length': total_length,
                            'last_updated': now,
                            'latest_created_at': latest_created_at,
                            'latest_sales_order_id': latest_sales_order_id
                        })
               ```
               
              - to get marker:
               
                ```python
                       marker = get_marker('sales_orders')
                       last_marker = marker.get('last_marker') if marker else None
                ```
              - to upddate marker:
                ```python
                      update_marker(
                                   'sales_orders',
                                   last_marker=new_marker_time,
                                   status=True,
                                   total_length=len(records),
                                   latest_created_at=new_latest_created_at,
                                   latest_sales_order_id=new_latest_id
                               )
                ```
              - to query database table:
                ```sql
                    SELECT * FROM sales_orders WHERE created_at > last_marker ORDER BY created_at ASC;
                ```
       - data naming rules:
          - <img width="758" height="102" alt="image" src="https://github.com/user-attachments/assets/b14f1cfd-a65a-427e-b0dd-edee26f13459" />
   4. Use terraform to create lambdas
       - upload to their corresponding s3 bucket and folder
   5. Use terrafrom to create step functions creating parallel processing
      - each lambda will connect the table in ToteSys and dump data to S3 bucket
      <img width="1322" height="473" alt="image" src="https://github.com/user-attachments/assets/c2ed9024-4845-438d-afa4-856ff7cbc42f" />

       OR
      
      <img width="764" height="382" alt="image" src="https://github.com/user-attachments/assets/7b4036fc-d91d-4aca-96e6-b2f08cf65899" />

      OR

      Use 1 lambda and iterate the load for each table and save to corresponding S3 bucket folder
      <img width="579" height="328" alt="image" src="https://github.com/user-attachments/assets/3ef25ccf-539d-4183-9818-ccc559140656" />
      <img width="554" height="263" alt="image" src="https://github.com/user-attachments/assets/755aaccc-6c88-4ea1-ba78-fc9debd9430e" />

   6. Scheduling the runs creating Eventbridge target the step function for every 30mins a run:
      <img width="1204" height="498" alt="image" src="https://github.com/user-attachments/assets/dfb3a052-da55-4663-b5d5-ba51c888bf88" />
   7. Add cloudwatch to each lambda:
 
      <img width="572" height="242" alt="image" src="https://github.com/user-attachments/assets/982e2fe9-d3db-4ac9-b96e-8bd19338be78" />

- Processed Zone
   1. create python (lambda) transform data to fact and dim data files
      - 
   2. save the data to S3 buckets:
      
      <img width="176" height="422" alt="image" src="https://github.com/user-attachments/assets/9ed461f5-30e3-44fd-8722-77c8691251b0" />
      
- Warehouse
   1. load processed data from processed zone
   2. create or update tables in the "Aurora and RDS"
   
     
## Sprint 1:
 
