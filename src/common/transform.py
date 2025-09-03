import pandas as pd
import logging
from src.common.schema import Tables, schema_design, dim_date

logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s'
                    )

logger = logging.getLogger(__name__)

class Transform:
    def __init__(self, table_name :str, df :pd.DataFrame):
        self.df_input = df.copy()
        self.table_name = table_name
        self.model = Tables
        self.ingest_tables = [k for k in Tables.__dict__.keys() if not k.startswith("__")]
        self.schema_design = schema_design
        self.transform_tb = self.get_transform_table()
        self.dependecy_tb = self.get_schema_dependencies()

    def get_table_design(self):
        return self.ingest_tables.copy()
    
    def get_transform_table(self):
        try:
            self.transform_tb = getattr(self.model, self.table_name)
            return self.transform_tb.copy()
        except Exception as e:
            logger.info(e)
            return None

    def get_schema_dependencies(self):
        try:
            self.dependecy_tb = getattr(self.schema_design, list(self.transform_tb.keys())[0])
            return self.dependecy_tb.copy()
        except Exception as e:
            logger.info(e)
            return None
        
    def get_table_design_contents(self):
        table_name = list(self.transform_tb.keys())[0]
        table_class = self.transform_tb.values()
        return table_name, table_class
    
    def merge_dataframe(self, dependent_df :pd.DataFrame, table_nm :str, merge_key :str) -> pd.DataFrame:
        try:
            df = self.df_input.copy()
            if len(dependent_df)>0: 
                if merge_key in dependent_df.columns:
                    if 'created_at' in dependent_df.columns:
                        dependent_df = dependent_df.drop(['created_at'], axis=1)
                    if 'last_updated' in dependent_df.columns:
                        dependent_df = dependent_df.drop(['last_updated'], axis=1)
                    df = df.merge(dependent_df, on = merge_key, how="left")
                    return df
            logger.warning(f"[WARNING] Table Merging Error: from {self.table_name} to {table_nm} by key {merge_key}")
            default_name = f'{self.table_name}__default__'
            df[default_name] = ""
            for id, row in df.iterrows():
                df.loc[id, default_name] = f"{self.table_name}:{merge_key}={row[merge_key]}"
            return df
        except Exception as e:
            logger.info(e)
            return self.df_input
    
    def transform(self):
        output_df = pd.DataFrame()
        name = None
        try:
            if len(self.df_input) > 0:
                name, class_content = self.get_table_design_contents()
                annotations = next(iter(class_content)).__annotations__ # get the class items
                if 'dependency_tables' in self.dependecy_tb.keys():
                    dependent_table = pd.DataFrame()
                    merge_keys = self.dependecy_tb['dependency_tables']
                    for table_name, foregin_key in merge_keys.items():
                        # require function to load depend table from s3 bucket
                        # *** dependent_table = <load depend table function> ***
                        self.df_input = self.merge_dataframe(dependent_table, table_name, foregin_key)
                for header, field_type  in annotations.items(): # header: column name, field_type: data type
                    if header in self.df_input.columns:
                        output_df[header] = self.df_input[header].astype(field_type)
                        # if data requires special format:
                        if 'data_format' in self.dependecy_tb.keys():
                            format_dict = self.dependecy_tb['data_format']
                            output_df[header] = output_df[header].map(format_dict['unit_price'])
                    elif f'{self.table_name}__default__'in self.df_input.columns:
                        output_df[header] = self.df_input[f'{self.table_name}__default__']
                    else:
                        output_df[header] = None
                return output_df, name
        except Exception as e:
            logger.info(e)
            return output_df, name

    