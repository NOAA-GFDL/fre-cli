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
        self.js = json_schema
        self.a = application

        # case where the yaml is an actual configuration file
        if not isinstance(yaml, dict):
            if not Path(yaml).resolve().is_file():
                fre_logger.error("YAML configuration file not found: %s", yaml)
                raise ValueError("YAML configuration file DNE. Fix path to proceed.")

            # for uwtools
            self.config_path = Path(yaml).resolve()
            self.config_data = None
            self.ymldict = helpers.yaml_load(self.config_path)

        # case where the yaml information is loaded and parsed as a dictionary
        else:
            self.ymldict = yaml

            # for uwtools
            self.config_path = None
            self.config_data = self.ymldict

    def validate_schema_provided(self):
        """
        Use the uw config validate tool to validate the yaml information against
        the json schema.
        """
        schema = Path(self.js).resolve()
        result = config.validate(schema_file = schema,
                                 config_data = self.config_data,
                                 config_path = self.config_path,
                                 stdin_ok=False)
        return result

    def validate_schema_unprovided(self):
        """
        Use the uw config validate tool to validate the yaml information against
        the json schema.
        """
        if not self.a:
            fre_logger.error("No application name passed.")
            raise ValueError("If no schema file is specified, the application name must be ",
                             "passed to determine which schema to validate against.")
        if not self.ymldict.get(self.a):
            fre_logger.error("Application name %s does not exist in the YAML.", self.a)
            fre_logger.error("Possible applications to choose from: %s", self.ymldict.keys())
            raise ValueError("Pass the correct application name.")

        fre_logger.warning("NO SCHEMA FILE GIVEN, PARSING YAML BY DEFAULT")
        schema_url = self.ymldict.get(self.a).get("schema").get("repository")
        schema_version = self.ymldict.get(self.a).get("schema").get("version")
        schema_filepath = self.ymldict.get(self.a).get("schema").get("file_path")

        use_uwtools_logger()
        with TemporaryDirectory(prefix = "fre-schema-") as tmp_dir:
            subprocess.run( ['git', 'clone', f'--branch={schema_version}', schema_url,
                                       f'{tmp_dir}/schema'], capture_output = True,
                                       text = True, check = True)
#            #maybe for some better error message
#            schema_info = f" {self.schema_url}, file: {self.schema_filepath}"
            result = config.validate(schema_file = Path(f'{tmp_dir}/schema/{schema_filepath}'),
                                     config_data = self.config_data,
                                     config_path = self.config_path,
                                     stdin_ok=False)
        return result

def validate_subtool(yaml: Union[str, dict], json_schema: str, application: str):
    """
    Validate the YAML file against the JSON schema using the uwtools validate tool.
    The uwtools confguration tool can accept either a YAML file or dictionary to
    validate against.

    :param yaml: is the YAML file to validate
    :type yaml: string or dictionary
    :param json_schema: is the json schema to validate the YAML against
    :type json_schema: string
    :raises ValueError: if neither --json-schema or --application are passed,
                        if --json-schema and --application are both passed, and
                        if the YAML is not valid
    """
    if not json_schema and not application:
        fre_logger.error("If no explicit json schema is specified (through --json-schema), "
                         "the user must pass --application [application name] for the validate "
                         "subtool to discover which schema to validate against through the YAML.")
        raise ValueError("*** MUST PASS EITHER --json-schema OR --application ***")
    if json_schema and application:
        fre_logger.error("Both --json-schema AND application were passed and may conflict. The option "
                         "--application is used to parse the yaml to find the schema file to validate "
                         "against. Please specify one or the other.")
        raise ValueError("*** MUST PASS EITHER --json-schema OR --application ***")

    # initiliaze object
    init_obj = ValidateYaml(yaml, json_schema, application)

    # validate the yaml against the json schema
    fre_logger.info("Validating YAML information...")
    if json_schema:
        result = init_obj.validate_schema_provided()  #this will use provided schema
    else:
        result = init_obj.validate_schema_unprovided() #this will parse yaml to find schema

    ### Error msg will really only look nice if the yaml is a file, NOT a dict
    if not result:
        fre_logger.error("")
        fre_logger.error("*** ERR: YAML CONFIG NOT VALID ***")
        fre_logger.error("     - YAML CONFIG: %s", yaml)

        if json_schema:
            fre_logger.error("     - SCHEMA: %s", json_schema)
        else:
            fre_logger.error("     - SCHEMA: Provided through YAML under %s", application)

        raise ValueError("*** FIX YAML CONFIGURATION TO CONTINUE ***")

    fre_logger.info("    YAML dictionary VALID.")

################HOW TO CONSTRAIN OR GIVE GOOD ERROR MESSAGE FOR APPLICATION.....
