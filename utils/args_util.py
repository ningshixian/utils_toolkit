import os
import argparse
import numpy as np
import requests
import json
from dotmap import DotMap


def get_argv():
    parser = argparse.ArgumentParser(
        description="Example on how to use argparse", prog="argparse example"
    )
    parser.add_argument('-e', '--environment', dest='environment', type=str, help='operating environment',
                        default='sit')
    parser.add_argument('-ap', '--apollo_private_key_path', dest='apollo_private_key_path', type=str, help='apollo_private_key_path',
                        default='/etc/apollo/apollo_private_key')
    parser.add_argument('-at', '--apollo_token', dest='apollo_token', type=str, help='apollo_token')
    parser.add_argument('-ak', '--apollo_key', dest='apollo_key', type=str, help='apollo_key')
    parser.add_argument('-ac', '--apollo_cluster', dest='apollo_cluster', type=str, help='cluster name in apollo',
                        default='sit')
    parser.add_argument('-aaid', '--apollo_app_id', dest='apollo_app_id', type=str, help='app id in apollo',
                        default='aicare')
    parser.add_argument('-auri', '--apollo_uri', dest='apollo_uri', type=str, help='uri in apollo',
                        default='xxx')
    parser.add_argument('-ans', '--apollo_namespace', dest='apollo_namespace', type=str, help='namespace in apollo')
    parser.add_argument('-mp', '--model_path', dest='model_path', type=str, help='model_path')
    
    args = parser.parse_args()
    if args.verbose:
        print("~ Very Verbose!")
    else:
        print("~ Not verbose")
    return args


def get_config_from_json(json_file):
    """
    Get the config from a json file
    :param json_file:
    :return: config(namespace) or config(dictionary)
    """
    # parse the configurations from the config json file provided
    with open(json_file, 'r') as config_file:
        config_dict = json.load(config_file)

    # convert the dictionary to a namespace using bunch lib
    config = DotMap(config_dict)

    return config, config_dict


ARGS = get_argv()
CONFIG, CONFIG_DICT = get_config_from_json(ARGS.config)
