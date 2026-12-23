"""
tests routines in fre.yamltools.validate_script
"""
import pprint
from pathlib import Path

import pytest
import yaml
import json
from fre.yamltools import combine_yamls_script as cy
from fre.yamltools import validate_script as vs

## SET-UP
TEST_DIR = Path("fre/yamltools/tests")
IN_DIR = Path(f"{TEST_DIR}/yamls")
SCHEMA_DIR = Path("fre/gfdl_msd_schemas/FRE")

@pytest.fixture
def ymldict_example():
    """
    Provide example YAML configuration dictionary to validate.
    """
    yml_dict = {
                 "postprocess": {
                     "schema": {
                         "repository": "https://github.com/NOAA-GFDL/gfdl_msd_schemas",
                         "version": "main",
                         "file_path": "FRE/fre_pp.json"
                         },
                     "settings": {
                         "site": "site1"
                         }
                     }
               }
    
    return yml_dict

@pytest.fixture
def resolved_ymlfile_example(tmp_path, ymldict_example):
    """
    Provide example YAML configuration file to validate.
    """
    yml_path = tmp_path/"resolved.yaml"
    with open(yml_path, 'w') as f:
        yaml.dump(ymldict_example, f)

    return yml_path

@pytest.fixture
def schema_example(tmp_path):
    """
    Provide example JSON schema for YAML validation
    """
    schema_path = tmp_path/"schema.json"

    schema_dict = {
        "type": "object",
            "properties": {
                "postprocess": {
                    "type": "object",
                    "properties": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "repository": {
                                    "type": "string",
                                    "format": "uri"
                                },
                                "version": {
                                    "type": "string"
                                },
                                "file_path": {
                                    "type": "string"
                                }
                            },
                        },
                        "settings": {
                            "type": "object",
                            "properties": {
                                "site": {
                                    "type": "string"
                                }     
                            }
                        }
                    },
                    "required": ["schema", "settings"]
                }
            }
        }
                          
    with open(schema_path, 'w') as f:
        json.dump(schema_dict, f)

    return schema_path

def test_valid_ymlfile_with_schema(resolved_ymlfile_example, schema_example):
    """
    Validate the yaml file with a provided schema.
    """
    vs.validate_subtool(yaml = resolved_ymlfile_example,
                        json_schema = schema_example,
                        application = None)

@pytest.mark.xfail(reason="yml schema inconsistent until we like schema section in yaml for validation")
def test_valid_ymlfile_without_schema(caplog, tmp_path):
    """
    Validate yaml FILE with "--application" passed to parse the YAML for the schema.
    """
    test_ymls = Path("fre/yamltools/tests/yamls")
    yamls = (f"{test_ymls}/model.yaml,"
             f"{test_ymls}/settings.yaml,"
             f"{test_ymls}/pp_yamls/pp.c96_amip.yaml")

    ymldict =  cy.yamltools_combine_subtool(yamls = yamls,
                                            experiment = "experiment",
                                            platform = "ptest",
                                            target = "ttest",
                                            output = tmp_path/"config.yaml",
                                            no_clean = False)

    vs.validate_subtool(yaml = ymldict,
                        json_schema = None,
                        application = "postprocess")

    assert "Validating YAML information..." in caplog.text
    assert "YAML dictionary VALID." in caplog.text

def test_ymldict_schema(ymldict_example, schema_example):
    """
    Validate the yaml dictionary with a provided schema
    """
    vs.validate_subtool(yaml = ymldict_example,
                        json_schema = schema_example,
                        application = None)

@pytest.mark.xfail(reason="yml schema inconsistent until we like schema section in yaml for validation")
def test_ymldict_noschema(ymldict_example, caplog):
    """
    Validate yaml dictionary with "--application" passed to parse the YAML for the schema.
    """
    test_ymls = Path("fre/yamltools/tests/yamls")
    yamls = (f"{test_ymls}/model.yaml,"
             f"{test_ymls}/settings.yaml,"
             f"{test_ymls}/pp_yamls/pp.c96_amip.yaml")

    ymldict =  cy.yamltools_combine_subtool(yamls = yamls,
                                            experiment = "experiment",
                                            platform = "ptest",
                                            target = "ttest",
                                            output = None,
                                            no_clean = False)

    vs.validate_subtool(yaml = ymldict,
                        json_schema = None,
                        application = "postprocess")

    assert "Validating YAML information..." in caplog.text
    assert "YAML dictionary VALID." in caplog.text

def test_schema_and_application_passed(ymldict_example, schema_example):
    """
    both schema and application passed
    """
    with pytest.raises(ValueError, match = "MUST PASS EITHER --json-schema OR --application"):
        vs.validate_subtool(yaml = ymldict_example,
                            json_schema = schema_example,
                            application = "postprocess")

def test_noschema_noapplication(ymldict_example, schema_example):
    """
    no schema or application passed
    """
    with pytest.raises(ValueError, match = "MUST PASS EITHER --json-schema OR --application"):
        vs.validate_subtool(yaml = ymldict_example,
                            json_schema = None,
                            application = None)

def test_invalid_yml(ymldict_example, caplog):
    """
    yml is not valid against schema
    """
    with pytest.raises(ValueError, match = "FIX YAML CONFIGURATION TO CONTINUE"):
        vs.validate_subtool(yaml = ymldict_example,
                            json_schema = None,
                            application = "postprocess")

#    assert "ERR: YAML CONFIG NOT VALID" in caplog.text

def test_missing_ymlfile(tmp_path, schema_example):
    """
    yaml file dne
    """
    with pytest.raises(ValueError, match = "YAML configuration file DNE. Fix path to proceed."):
        vs.validate_subtool(yaml = tmp_path/"dne.yaml",
                            json_schema = schema_example,
                            application = None)

def test_wrong_application_name(ymldict_example, caplog):
    """
    wrong application name
    """
    with pytest.raises(ValueError, match = "Pass the correct application name."):
        vs.validate_subtool(yaml = ymldict_example,
                            json_schema = None,
                            application = "analysis")

#############################################
# schema clone failure?
