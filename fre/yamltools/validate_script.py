"""
Use the uwtools config validate tool to validate YAML configurations against
a provided JSON schema.
"""
import logging
import subprocess
from pathlib import Path
from typing import Union
from tempfile import TemporaryDirectory
from uwtools.api import config
from uwtools.api.logging import use_uwtools_logger
from fre.yamltools import helpers

fre_logger = logging.getLogger(__name__)

class ValidateYaml():
    """
    Validate YAML configurations against a JSON schema.

    If a json schema to validate against is not explicitly given,
    the default behavior is to parse the yaml (provided the application
    name) and retrieve the schema specified.
 
    :ivar y: is the YAML configuration
    :vartype y: str | dictionary
    :ivar js: is the .json schema file to validate against
    :vartype js: str
    :ivar a: is the application name
    :vartype a: str
    """
    def __init__(self, yaml, json_schema, application):
        self.y = yaml
        self.js = json_schema
        self.a = application

        # case where the yaml is an actual configuration file
        if not isinstance(self.y, dict):
            if not Path(self.y).resolve().is_file():
                fre_logger.error(f"YAML configuration file not found: {self.y}")
                raise ValueError("YAML configuration file DNE. Fix path to proceed.")

            self.config_path = Path(self.y).resolve()
            self.config_data = None

            if self.js is None:
                fre_logger.warning("NO SCHEMA FILE GIVEN, PARSING YAML BY DEFAULT")
                yml_dict = helpers.yaml_load(self.config_path)
                self.schema_url = yml_dict.get(application).get("schema").get("repo")
                self.schema_version = yml_dict.get(application).get("schema").get("version")
                self.schema_file = yml_dict.get(application).get("schema").get("file")

        # case where the yaml information is loaded and parsed as a dictionary
        else:
            self.config_path = None
            self.config_data = self.y

            if self.js is None:
                fre_logger.warning("NO SCHEMA FILE GIVEN, PARSING YAML BY DEFAULT")
                self.schema_url = self.y.get(application).get("schema").get("repo")
                self.schema_version = self.y.get(application).get("schema").get("version")
                self.schema_file = self.y.get(application).get("schema").get("file")

    def validate(self):
        """
        Use the uw config validate tool to validate the yaml information against
        the json schema.

        :raises ValueError: if config.validate passes False and the YAML is not valid 
        """
        use_uwtools_logger()
        if self.js is None:
            with TemporaryDirectory(prefix = "fre-schema-") as tmp_dir:
                schema = subprocess.run( ['git', 'clone', f'--branch={self.schema_version}', self.schema_url,
                                           f'{tmp_dir}/gfdl_msd_schema'], capture_output = True,
                                           text = True, check = True)
                schema_info = f" {self.schema_url}, file: {self.schema_file}"
                result = config.validate(schema_file = Path(f'{tmp_dir}/gfdl_msd_schema/FRE/{self.schema_file}'),
                                         config_data = self.config_data,
                                         config_path = self.config_path,
                                         stdin_ok=False)
        else:
            schema_info = Path(self.js).resolve()
            result = config.validate(schema_file = schema_info,
                                     config_data = self.config_data,
                                     config_path = self.config_path,
                                     stdin_ok=False)

####raise will only look nice if the yaml is a file, NOT a dict
        if not result:
            fre_logger.error("")
            fre_logger.error("*** ERR: YAML CONFIG NOT VALID AGAINST SCHEMA ***")
            fre_logger.error(f"     - YAML CONFIG: {self.config_path}")
            fre_logger.error(f"     - SCHEMA: {schema_info}")
            raise ValueError(f"*** FIX YAML CONFIGURATION TO CONTINUE ***")

def validate_subtool(yaml: Union[str, dict], json_schema: str, application: str):
    """
    Validate the YAML file against the JSON schema. 

    :param yaml: is the YAML file to validate
    :type yaml: string or dictionary
    :param json_schema: is the json schema to validate the YAML against
    :type json_schema: string
    :raises ValueError: if neither --json-schema or --application are passed and
                        if --json-schema and --application are both passed
    """
    if not json_schema and not application:
        fre_logger.error("If no explicit json schema is specified (through --json-schema), "
                         "the user must pass --application [application name] for the validate "
                         "subtool to discover which schema to validate against through the YAML.")
        raise ValueError(" *** MUST PASS EITHER --json-schema OR --application ***")
    elif json_schema and application:
        fre_logger.error("Both --json-schema AND application were passed and may conflict. The option "
                         "--application is used to parse the yaml to find the schema file to validate "
                         "against. Please specify one or the other.")
        raise ValueError(" *** MUST PASS EITHER --json-schema OR --application ***")

    # initiliaze object 
    init_obj = ValidateYaml(yaml, json_schema, application)

    # validate the yaml against the json schema
    validate_rtype = init_obj.validate()
