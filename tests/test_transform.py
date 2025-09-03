import pandas as pd
import pytest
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
def mock_sample_payment_df():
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
def mock_sample_dependency_df():
    df_staff = pd.DataFrame()

    return df_staff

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
    tf, name = t.transform()
    print(f"table: {name}, tf type: {type(tf)}")
    print(tf)
    assert isinstance(tf, pd.DataFrame)

def test_transform_merging_tables(mock_sample_payment_df):
    # arrange
    staff, department = mock_sample_payment_df
    table_name = 'staff'
    merge_key = 'department_id'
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

def test_transform_merging_empty_table(mock_sample_payment_df):
    # arrange
    staff, _ = mock_sample_payment_df
    department = pd.DataFrame()
    table_name = 'staff'
    merge_key = 'department_id'
    # act
    t = Transform(table_name, staff)
    dependecy_tb = t.get_schema_dependencies()
    print(f"dependecy_tb: {dependecy_tb}")
    output = t.merge_dataframe(department, 'department', merge_key)
    print(output)
    # assert
    assert isinstance(output, pd.DataFrame)
    assert len(output) == len(staff)

def test_transform_ouput_dependent_table(mock_sample_payment_df):
    # Arrange
    staff, department = mock_sample_payment_df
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
    t.dependecy_tb = dependency_tb  # Set dependency info manually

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

def test_transform_ouput_for_empty_dependent_table(mock_sample_payment_df):
    # Arrange
    staff, _ = mock_sample_payment_df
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
    t.dependecy_tb = dependency_tb  # Set dependency info manually

    # Act: Mock the part where dependent_table is supposed to be loaded
    with patch.object(t, 'merge_dataframe', wraps = t.merge_dataframe) as mock_merge:
        # we don't mock the dependency table, it will fall back as empty default dataframe
        output_df, name = t.transform()
    print(f"table name: {name}")
    print(output_df)
    # Assert
    assert not output_df.empty

    