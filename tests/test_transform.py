import pandas as pd
import pytest
import logging
from unittest.mock import patch
from src.common.transform import Transform

@pytest.fixture
def mock_sample_design_df():
    df = pd.DataFrame()
    df['design_id'] = [1,2,3]
    df['created_at'] = ['03/11/2022  14:20:48',
                        '03/11/2022  14:20:50',
                        '03/11/2022  14:20:50']
    df['design_name'] = ['Wooden','Steel','Steel']
    df['file_location'] = ['/lib','/etc/periodic','/System']
    df['file_name'] = ['wooden-20201128-jdvi.json','steel-20210725-fcxq.json','steel-20210621-13gb.json']
    df['last_updated'] = ['03/11/2022  14:20:50',
                        '03/11/2022  14:20:50',
                        '03/11/2022  14:20:50']

    return df

@pytest.fixture
def mock_sample_pdependency_df():
    staff = pd.DataFrame()
    staff['staff_id'] = [1,2,3,4,5]
    staff['first_name'] = ['Jeremie','Deron','Jeanette','Ana','Magdalena']
    staff['last_name'] = ['Franey','Beier','Erdman','Glover','Zieme']
    staff['department_id'] = [2,6,6,3,8]
    staff['email_address'] = ['jeremie.franey@terrifictotes.com',
                              'deron.beier@terrifictotes.com',
                              'jeanette.erdman@terrifictotes.com',
                              'ana.glover@terrifictotes.com',
                              'magdalena.zieme@terrifictotes.com']
    staff['created_at'] = ['03/11/2022  14:20:52',
                           '03/11/2022  14:20:52',
                           '03/11/2022  14:20:52',
                           '03/11/2022  14:20:52',
                           '03/11/2022  14:20:52']
    staff['last_updated'] = ['03/11/2022  14:20:52',
                           '03/11/2022  14:20:52',
                           '03/11/2022  14:20:52',
                           '03/11/2022  14:20:52',
                           '03/11/2022  14:20:52']
    
    department = pd.DataFrame()
    department['department_id'] = [1,2,3,4,5,6,7,8]
    department['department_name'] = ['Sales','Purchasing','Production','Dispatch','Finance','Facilities','Communications','HR']
    department['location'] = ['Manchester','Manchester','Leeds','Leds','Manchester','Manchester','Leeds','Leeds']
    department['manager'] = ['Richard Roma','Naomi Lapaglia','Chester Ming','Mark Hanna','Jordan Belfort','Shelley Levene','Ann Blake','James Link']
    department['created_at'] = ['03/11/2022  14:20:50',
                                '03/11/2022  14:20:50',
                                '03/11/2022  14:20:50',
                                '03/11/2022  14:20:50',
                                '03/11/2022  14:20:50',
                                '03/11/2022  14:20:50',
                                '03/11/2022  14:20:50',
                                '03/11/2022  14:20:50']
    department['last_updated'] = ['03/11/2022  14:20:50',
                                '03/11/2022  14:20:50',
                                '03/11/2022  14:20:50',
                                '03/11/2022  14:20:50',
                                '03/11/2022  14:20:50',
                                '03/11/2022  14:20:50',
                                '03/11/2022  14:20:50',
                                '03/11/2022  14:20:50']

    return staff, department

@pytest.fixture
def mock_sample_payment_df():
    df = pd.DataFrame()
    df['payment_id'] = [1,2,3,4,5]
    df['created_at'] = ['03/11/2022  14:20:52',
                        '03/11/2022  14:20:52',
                        '03/11/2022  14:20:52',
                        '03/11/2022  14:20:52',
                        '03/11/2022  14:20:52']
    df['last_updated'] = ['07/11/2022  07:55:12',
                          '03/11/2022  14:20:52',
                          '03/11/2022  14:20:52',
                          '07/11/2022  07:55:12',
                          '03/11/2022  14:20:52']
    df['transaction_id'] = [1,2,3,4,5]
    df['counterparty_id'] = [17,15,18,11,17]
    df['payment_amount'] = [56925.44,552548.62,205952.22,134075.69,57067.2]
    df['currency_id'] = [2,2,3,2,2]
    df['payment_type_id'] = [3,3,1,3,3]
    df['paid'] = ['TRUE','FALSE','FALSE','TRUE','FALSE']
    df['payment_date'] = ['07/11/2022','04/11/2022','03/11/2022','07/11/2022','06/11/2022']
    df['company_ac_number'] = [52923196,67305075,81718079,36643778,66213052]
    df['counterparty_ac_number'] = [32957646,31622269,47839086,95044396,91659548]
    return df

@pytest.fixture
def mock_sample_dim_counterparty_df():
    df_cp = pd.DataFrame()
    df_cp['counterparty_id'] = [1,2,3]
    df_cp['counterparty_legal_name'] = ['Fahey and Sons','Leannon, Predovic and Morar','Armstrong Inc']
    df_cp['legal_address_id'] = [15,28,2]
    df_cp['commercial_contact'] = ['Micheal Toy','Melba Sanford','Jane Wiza']
    df_cp['delivery_contact'] = ['Mrs. Lucy Runolfsdottir','Jean Hane III','Myra Kovacek']
    df_cp['created_at'] = ['03/11/2022 14:20','03/11/2022 14:20','03/11/2022 14:20']
    df_cp['last_updated'] = ['03/11/2022 14:20','03/11/2022 14:20','03/11/2022 14:20']

    df_add = pd.DataFrame()
    df_add['address_id'] = [2,15,28]
    df_add['address_line_1'] = ['179 Alexie Cliffs','605 Haskell Trafficway','079 Horacio Landing']
    df_add['address_line_2'] = [None,'Axel Freeway',None]
    df_add['district'] = [None,None,None]
    df_add['city'] = ['Aliso Viejo','East Bobbie','Utica']
    df_add['postal_code'] = ['99305-7380','88253-4257','93045']
    df_add['country'] = ['San Marino','Heard Island and McDonald Islands','Austria']
    df_add['phone'] = ['9621 880720','9687 937447','7772 084705']
    df_add['created_at'] = ['03/11/2022  14:20:50','03/11/2022  14:20:50','03/11/2022  14:20:50']
    df_add['last_updated'] = ['03/11/2022  14:20:50','03/11/2022  14:20:50','03/11/2022  14:20:50']
    return df_cp, df_add

@pytest.fixture
def mock_sample_dim_currency_df():
    df = pd.DataFrame()
    df['currency_id']	= [1,2,3]
    df['currency_code']	= ['GBP','USD','EUR']
    df['created_at']	= ['03/11/2022  14:20:50','03/11/2022  14:20:50','03/11/2022  14:20:50']
    df['last_updated']  = ['03/11/2022  14:20:50','03/11/2022  14:20:50','03/11/2022  14:20:50']
    return df


def test_transform_return_model_fields():
    # arrange
    t = Transform('payment', pd.DataFrame())

    result = t.get_table_design()
    print(f"table: {result}")
    print(type(result))
    assert isinstance(result, list)

def test_get_trasnform_table():
    t = Transform('payment', pd.DataFrame())
    result = t.get_transform_table()
    print(result)
    assert list(result.keys())[0] == 'fact_payment'

def test_get_trasnform_schema_dependencies():
    t = Transform('counterparty', pd.DataFrame())
    result = t.get_schema_dependencies()
    print(f"transformation dependencies: {result}")
    assert 'col_names' in list(result.keys())

def test_get_trasnform_get_target_table_design():
    t = Transform('payment', pd.DataFrame())
    name, class_content = t.get_table_design_contents()
    print(f"name: {name}, class_content: {class_content}, {next(iter(class_content))}")
    print(f"name type: {type(name)}, class_content type: {type(class_content)}")
    assert name == 'fact_payment'

def test_transform_sample_dim_table_without_dependency(mock_sample_design_df):
    t = Transform('design', mock_sample_design_df)
    tf, name = t.get_transform()
    print(f"table: {name}, tf type: {type(tf)}")
    print(tf)
    assert isinstance(tf, pd.DataFrame)

def test_transform_merging_tables(mock_sample_pdependency_df, caplog):
    # arrange
    staff, department = mock_sample_pdependency_df
    table_name = 'staff'
    merge_key = 'department_id'
    with caplog.at_level(logging.INFO):
        # act
        t = Transform(table_name, staff)
        dependecy_tb = t.get_schema_dependencies()
        print(f"dependecy_tb: {dependecy_tb}")
        output = t.merge_dataframe(department, 'department', merge_key)
        print(output)
        # assert
        assert isinstance(output, pd.DataFrame)
        assert len(output) == len(staff)
        assert all(True for col in ['department_name', 'location'] if col in output.columns)
        assert all(row['department_name'] == department.loc[department['department_id'] == row['department_id'], 'department_name'
        ].iloc[0] for _, row in output.iterrows())
        assert all(row['location'] == department.loc[department['department_id'] == row['department_id'], 'location'
        ].iloc[0] for _, row in output.iterrows())
        print(f"loggings: {caplog.text}")
        assert "successful" in caplog.text

def test_transform_merging_empty_table(mock_sample_pdependency_df, caplog):
    # arrange
    staff, _ = mock_sample_pdependency_df
    department = pd.DataFrame()
    table_name = 'staff'
    merge_key = 'department_id'
    with caplog.at_level(logging.INFO):
        # act
        t = Transform(table_name, staff)
        dependecy_tb = t.get_schema_dependencies()
        print(f"dependecy_tb: {dependecy_tb}")
        output = t.merge_dataframe(department, 'department', merge_key)
        print(output)
        # assert
        assert isinstance(output, pd.DataFrame)
        assert len(output) == len(staff)
        print(f"loggings: {caplog.text}")
        assert "[WARNING]" in caplog.text

def test_transform_ouput_dependent_table(mock_sample_pdependency_df,caplog):
    # Arrange
    staff, department = mock_sample_pdependency_df
    table_name = 'staff'
    merge_key = 'department_id'
    
    # Create dependency table config
    dependency_tb = {
        'dependency_tables': {
            'department': merge_key
        }
    }

    # Create Transform instance
    t = Transform(table_name, staff)
    t.dependency_tb = dependency_tb  # Set dependency info manually

    # Act: Mock the part where dependent_table is supposed to be loaded
    with patch.object(t, 'merge_dataframe', wraps = t.merge_dataframe) as mock_merge:
        # Instead of loading from S3, inject department DataFrame
        mock_merge.side_effect = lambda df, table, key: staff.merge(department, left_on=key, right_on=key)
        
        output_df, name = t.transform()
    print(f"table name: {name}")
    print(output_df)
    # Assert
    assert not output_df.empty
    assert 'department_name' in output_df.columns
    mock_merge.assert_called()

def test_transform_ouput_for_empty_dependent_table(mock_sample_pdependency_df, caplog):
    # Arrange
    staff, _ = mock_sample_pdependency_df
    table_name = 'staff'
    merge_key = 'department_id'
    
    # Create dependency table config
    dependency_tb = {
        'dependency_tables': {
            'department': merge_key
        }
    }

    # Create Transform instance
    t = Transform(table_name, staff)
    t.dependency_tb = dependency_tb  # Set dependency info manually
    with caplog.at_level(logging.INFO):
        # Act: Mock the part where dependent_table is supposed to be loaded
        with patch.object(t, 'merge_dataframe', wraps = t.merge_dataframe) as mock_merge:
            # we don't mock the dependency table, it will fall back as empty default dataframe
            output_df, name = t.transform()
        print(f"table name: {name}")
        print(output_df)
        # Assert
        assert not output_df.empty
        print(f"loggings: {caplog.text}")
        assert "[WARNING]" in caplog.text

def test_transform_sample_fac_table_without_dependency(mock_sample_payment_df):
    t = Transform('payment', mock_sample_payment_df)
    tf, name = t.get_transform()
    print(f"table: {name}, tf type: {type(tf)}")
    print(tf)
    dates_tf = t.get_dates()
    print(f"recorded dates: {dates_tf}")
    assert isinstance(tf, pd.DataFrame)    

def test_transform_output_dependent_table_and_diff_col_names(mock_sample_dim_counterparty_df):
    # Arrange
    counterparty, address = mock_sample_dim_counterparty_df
    table_name = 'counterparty'

    original_merge = Transform.merge_dataframe

    # Act
    with patch.object(Transform, 'merge_dataframe', autospec=True) as mock_merge:
        def side_effect(self, dependent_df, table_nm, merge_key):
            # Call the original method replacing dependent_df by prepared dataframe: address
            return original_merge(self, address, table_nm, merge_key)

        mock_merge.side_effect = side_effect

        t = Transform(table_name, counterparty)
        output_df, name = t.get_transform()

    # Print out results
    print(f"Table name: {name}")
    print(f"Table columns: {output_df.columns}")
    print(output_df)

    # Assert
    assert not output_df.empty
    mock_merge.assert_called()

def test_transform_for_triggering_additional_funcs(mock_sample_dim_currency_df):
    currency = mock_sample_dim_currency_df
    table_name = 'currency'

    t = Transform(table_name, currency)
    output_df, name = t.get_transform()

    # Print out results
    print(f"\nTable name: {name}")
    print(f"Table columns: {output_df.columns}")
    print(output_df)

    # Assert
    assert not output_df.empty

def test_transform_if_table_not_in_shema(mock_sample_pdependency_df, caplog):
    _, department = mock_sample_pdependency_df
    table_name = 'department'
    with caplog.at_level(logging.INFO):
        t = Transform(table_name, department)
        output_df, name = t.get_transform()
        print(caplog.text)
        # Assert
        assert output_df.empty
        assert name == None
        assert 'No transformation found for the table' in caplog.text

from src.common.utils import get_process_table_name
def test_get_target_table_name():
    table_name = "counterparty"
    output = get_process_table_name(table_name)
    print(f"output: {output}, type: {type(output)}")
    assert output == 'dim_counterparty'

def test_get_target_none_table_name():
    table_name = "department"
    output = get_process_table_name(table_name)
    print(f"output: {output}, type: {type(output)}")
    assert output == 'department-None'