import pandas as pd
import logging
from datetime import date, time
from src.common.utils import *
from src.common.schema import Tables, schema_design
from src.common.split import split_datetime
from src.common.trigger_functions import trigger_functions
from src.common.read_s3 import Read_s3
from src.common.filter_dates import build_dim_date_from_series


logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s'
                    )

logger = logging.getLogger(__name__)

class Transform:
    def __init__(self, table_name :str, df :pd.DataFrame,files :dict=None, read_s3 :object = None):
        self.df_input = df.copy()
        self.table_name = table_name
        self.model = Tables
        self.ingest_tables = [k for k in Tables.__dict__.keys() if not k.startswith("__")]
        self.schema_design = schema_design
        self.transform_tb = self.get_transform_table()
        self.dependency_tb = self.get_schema_dependencies()
        self.date_df = pd.Series()
        self.files = files
        self.read_s3 = read_s3
        self.__output_df = self.transform()  

    def get_table_design(self):
        return self.ingest_tables.copy()
    
    def get_transform_table(self):
        try:
            if hasattr(self.model, self.table_name):
                self.transform_tb = getattr(self.model, self.table_name)
                return self.transform_tb.copy()
            else:
                logging.warning(f"Table '{self.table_name}' not found in Tables.")
                return None   
        except Exception as e:
            logger.error(e)
            return None

    def get_schema_dependencies(self):
        try:
            if self.transform_tb:
                self.dependency_tb = getattr(self.schema_design, list(self.transform_tb.keys())[0])
                return self.dependency_tb.copy()
            else:
                self.dependency_tb = {}
                return None
        except Exception as e:
            logger.error(e)
            return None
        
    def get_table_design_contents(self):
        if self.transform_tb:
            table_name = list(self.transform_tb.keys())[0]
            table_class = self.transform_tb.values()
        else:
            table_name = None
            table_class = None
        return table_name, table_class
    
    def merge_dataframe(self, dependent_df :pd.DataFrame, table_nm :str, merge_key :str) -> pd.DataFrame:
        try:
            df = self.df_input.copy()
            if len(dependent_df)>0: 
                logger.info(f"[INFOR] Table Merging Start: from '{self.table_name}' to '{table_nm}' by key: {merge_key}")
                if merge_key in dependent_df.columns:
                    if 'created_at' in dependent_df.columns:
                        dependent_df = dependent_df.drop(['created_at'], axis=1)
                    if 'last_updated' in dependent_df.columns:
                        dependent_df = dependent_df.drop(['last_updated'], axis=1)
                    df = df.merge(dependent_df, on = merge_key, how="left")
                    logger.info(f"[INFOR] Table Merging successful: from '{self.table_name}' to '{table_nm}' by key: {merge_key}")
                    return df
            logger.warning(f"[WARNING] Table Merging Error: from '{self.table_name}' to '{table_nm}' by key: {merge_key}")
            default_name = f'{self.table_name}__default__'
            df[default_name] = ""
            for id, row in df.iterrows():
                df.loc[id, default_name] = f"{self.table_name}:{merge_key}={row[merge_key]}"
            return df
        except Exception as e:
            logger.error(e)
            return self.df_input
    
    def transform(self):
        output_df = pd.DataFrame()
        name = None
        try:
            name, class_content = self.get_table_design_contents()
            if not class_content:
                logger.warning(f"[WARNING] No transformation found for the table: '{self.table_name}'")
                return output_df, name
            annotations = next(iter(class_content)).__annotations__ # get the class items
            output_df = pd.DataFrame(columns=list(annotations.keys()))
            if len(self.df_input) > 0:
                #print(f"annotations: {list(annotations.keys())}")
                for key, content  in self.dependency_tb.items():
                    if 'dependency_tables' in key:
                        logger.info(f"[INFOR] Table: {name} start to merge depdency tables...")
                        dependent_table = pd.DataFrame()
                        merge_keys = content
                        for table_name, foregin_key in merge_keys.items():
                            # require function to load depend table from s3 bucket
                            # *** dependent_table = <load depend table function> ***
                            if self.files and self.read_s3:
                                file_name = self.files[table_name]
                                self.read_s3.file_name = file_name
                                dependent_table = self.read_s3.read_csv_from_s3()

                            self.df_input = self.merge_dataframe(dependent_table, table_name, foregin_key)
                        logger.info(f"[INFOR] Table: {name} merging dependency table: {table_name} Successful")
                    elif 'datetime_keys' in key:
                        logger.info(f"[INFOR] Table: {name} start to split date and time...")
                        datetime_keys = content
                        for col_name, out_col_names in datetime_keys.items():
                            _date, _time = split_datetime(self.df_input[col_name])
                            self.df_input[out_col_names[0]] = _date
                            self.df_input[out_col_names[1]] = _time
                            date_series = pd.concat([self.date_df, _date])
                            date_series = date_series.drop_duplicates()
                            self.date_df = date_series.reset_index(drop=True)
                            logger.info(f"[INFOR] Table: {name} dateseries = {self.date_df}")
                        logger.info(f"[INFOR] Table: {name} splitting datetime to date and time Successful")
                    elif 'col_names' in key:
                        logger.info(f"[INFOR] Table: {name} start to changing columns names...")
                        required_col_names = content
                        for col, val in required_col_names.items():
                            self.df_input = self.df_input.rename(columns={val: col})
                        logger.info(f"[INFOR] Table: {name} changing columns names Successful")
                    elif 'func' in self.dependency_tb.keys():
                        logger.info(f"[INFOR] Table: {name} start to apply functions...")
                        for funcs in content:
                            input_params = funcs['input_parameters']
                            inputs = tuple([self.df_input[param] for param in input_params])
                            triggered_output = trigger_functions(funcs['func_name'], inputs)
                            self.df_input[funcs['output_parmaeters']] = triggered_output
                        logger.info(f"[INFOR] Table: {name} applying functions Successful")
                # iterate class headers to provide output dataframe and correcting formats
                for header, field_type in annotations.items(): 
                    # header: column name, field_type: data type
                    if header in self.df_input.columns:
                        if field_type == bool:
                            output_df[header] = to_boolean(self.df_input[header])
                            logger.info(f"[INFOR] Table: {name} converting boolean format for {header} Successful")
                        elif field_type not in [date, time]:
                            type_map = {int: 'int64', float: 'float64', str: 'string'}
                            #output_df[header] = self.df_input[header].astype(type_map.get(field_type, 'object'))
                            if field_type is str:
                                output_df[header] = self.df_input[header].astype(type_map.get(field_type, 'object'))
                            else:
                                output_df[header] = self.df_input[header].fillna(0).astype(type_map.get(field_type, 'object'))
                            logger.info(f"[INFOR] Table: {name} converting {field_type} format for {header} Successful")
                        elif field_type == date:
                            #output_df[header] = pd.to_datetime(self.df_input[header]).dt.date
                            pd_date = build_dim_date_from_series(self.df_input[header], False)
                            output_df[header] = pd_date['date_id'].copy().astype(str)
                            _date = pd_date['date'].copy()
                            date_series = pd.concat([self.date_df, _date])
                            self.date_df = self.date_df.drop_duplicates()
                            self.date_df = date_series.reset_index(drop=True)
                            logger.info(f"[INFOR] Table: {name} converting date format Successful")
                        elif field_type == time:
                            output_df[header] = self.df_input[header].apply(lambda t: t.strftime('%H:%M:%S') if pd.notnull(t) else None)
                            logger.info(f"[INFOR] Table: {name} converting time format for {header} Successful")
                        else:
                            output_df[header] = self.df_input[header]
                        # if data requires special format:
                        if 'data_format' in self.dependency_tb.keys():
                            logger.info(f"[INFOR] Table: {name} data_format for {header}start...")
                            format_dict = self.dependency_tb['data_format']
                            if header in  format_dict.keys():
                                output_df[header] = output_df[header].map(format_dict[header])
                                logger.info(f"[INFOR] Table: {name} applying data format Successful")
                    elif f'{self.table_name}__default__'in self.df_input.columns:
                        output_df[header] = self.df_input[f'{self.table_name}__default__']
                    else:
                        output_df[header] = None
                logger.info(f"[INFOR] Table: {name} has been generated Successful")
                return output_df, name
            logger.warning(f"[WARNING] Table: {name} has been generated with NO content")
            return output_df, name
        except Exception as e:
                logger.error(e)
                return output_df, name

    def get_dates(self):
        return self.date_df.copy()

    def get_transform(self):
        return self.__output_df
        
    
    