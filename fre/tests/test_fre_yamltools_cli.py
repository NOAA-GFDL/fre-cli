"""
CLI Tests for the fre yamltools*

Tests the command-line-interface calls for tools in the fre yamltools suite. 
Each tool generally gets 3 tests:

- fre yamltools $tool, checking for exit code 0 (fails if cli isn't configured right)
- fre yamltools $tool --help, checking for exit code 0 (fails if the code doesn't run)
- fre yamltools $tool --optionDNE, checking for exit code 2 (fails if cli isn't configured 
  right and thinks the tool has a --optionDNE option)
      
We also have one significantly more complex test for combine-yamls, which needs to verify
that a command-line call to combine-yamls makes the same yaml that we expect
"""
from pathlib import Path

import yaml
from click.testing import CliRunner

from fre import fre


runner = CliRunner()


def test_cli_fre_yamltools():
    ''' fre yamltools '''
    result = runner.invoke(fre.fre, args=["yamltools"])
    assert result.exit_code == 2

def test_cli_fre_yamltools_help():
    ''' fre yamltools --help '''
    result = runner.invoke(fre.fre, args=["yamltools", "--help"])
    assert result.exit_code == 0

def test_cli_fre_yamltools_opt_dne():
    ''' fre yamltools optionDNE '''
    result = runner.invoke(fre.fre, args=["yamltools", "optionDNE"])
    assert result.exit_code == 2

def test_cli_fre_yamltools_combine():
    ''' fre yamltools combine '''
    result = runner.invoke(fre.fre, args=["yamltools", "combine"])
    assert result.exit_code == 2

def test_cli_fre_yamltools_combine_help():
    ''' fre yamltools combine --help '''
    result = runner.invoke(fre.fre, args=["yamltools", "combine", "--help"])
    assert result.exit_code == 0

def test_cli_fre_yamltools_combine_opt_dne():
    ''' fre yamltools combine optionDNE'''
    result = runner.invoke(fre.fre, args=["yamltools", "combine", "optionDNE"])
    assert result.exit_code == 2

def test_cli_fre_yamltools_piped_from_list(caplog):
    ''' fre list yamls -y [model.yaml] | fre yamtools combine '''
    frelist_out = runner.invoke(fre.fre, args=["list", "yamls", "-y", "fre/yamltools/tests/yamls/model.yaml"])
    assert frelist_out.exit_code == 0

    freyamltools_pipe = runner.invoke(fre.fre, args=["-v", "yamltools", "combine"], input=frelist_out.output)
    assert freyamltools_pipe.exit_code == 0
    assert "PIPED" in caplog.text

def test_cli_fre_yamltools_NOT_piped_from_list(caplog):
    ''' fre yamtools combine usage without fre list '''
    result = runner.invoke(fre.fre, args=["-v", "yamltools", "combine", "-y", "fre/yamltools/tests/yamls/model.yaml,fre/yamltools/tests/yamls/settings.yaml"])
    assert result.exit_code == 0
    assert "NOT PIPED" in caplog.text

def test_cli_fre_yamltools_validate():
    ''' fre yamltools validate '''
    result = runner.invoke(fre.fre, args=["yamltools", "validate"])
    assert result.exit_code == 2

def test_cli_fre_yamltools_validate_help():
    ''' fre yamltools validate --help '''
    result = runner.invoke(fre.fre, args=["yamltools", "validate", "--help"])
    assert result.exit_code == 0

def test_cli_fre_yamltools_validate_opt_dne():
    ''' fre yamltools validate optionDNE '''
    result = runner.invoke(fre.fre, args=["yamltools", "validate", "optionDNE"])
    assert result.exit_code == 2
