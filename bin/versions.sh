#!/bin/bash
#
# <meta:header>
#   <meta:licence>
#     Copyright (c) 2026, University of Manchester (http://www.manchester.ac.uk/)
#
#     This work is made available under the Creative Commons
#     Attribution-ShareAlike 4.0 International licence.
#
#     For details of the licence terms see:
#     https://creativecommons.org/licenses/by-sa/4.0/
#   </meta:licence>
# </meta:header>
#
# AIMetrics: [
#     {
#     "interval": "2026-12-23T16:36:53/2026-12-23T16:50:00",
#     "name": "@deepseek-ai/dsh",
#     "version": "0.2.2-rc.5",
#     "model": "deepseek-v4.1-flash-1017",
#     "contribution": {
#       "value": 100,
#       "units": "%"
#       }
#     },
#     {
#     "interval": "2026-12-27T06:06:54/2026-12-27T06:10:50",
#     "name": "@deepseek-ai/dsh",
#     "version": "0.2.2-rc.5",
#     "model": "deepseek-flash",
#     "contribution": {
#       "value": 56,
#       "units": "%"
#       }
#     }
#   ]
#
# A shell script to set the version numbers and file paths.
#

configfile=${1:?}

CALYCOPIS_ADMINAPI_SCHEMA_VERSION=$(
    yq '.adminapi.schema.version' "${configfile:?}"
    )

CALYCOPIS_ADMINAPI_SCHEMA_PATH=$(
    yq '.adminapi.schema.path' "${configfile:?}"
    )

CALYCOPIS_ADMINAPI_SPRING_VERSION=$(
    yq '.adminapi.spring.version' "${configfile:?}"
    )

CALYCOPIS_ADMINAPI_PYTHON_VERSION=$(
    yq '.adminapi.python.version' "${configfile:?}"
    )

CALYCOPIS_ADMINAPI_SCHEMA_FILE="calycopis-adminapi-${CALYCOPIS_ADMINAPI_SCHEMA_VERSION:?}.yaml"

export CALYCOPIS_ADMINAPI_SCHEMA_VERSION
export CALYCOPIS_ADMINAPI_SCHEMA_PATH
export CALYCOPIS_ADMINAPI_SPRING_VERSION
export CALYCOPIS_ADMINAPI_PYTHON_VERSION
export CALYCOPIS_ADMINAPI_SCHEMA_FILE

#
# Update GitHub environment variables.
if [ -n "${GITHUB_ENV:-}" ]
then
cat >> "${GITHUB_ENV}" << EOF
CALYCOPIS_ADMINAPI_SCHEMA_VERSION=${CALYCOPIS_ADMINAPI_SCHEMA_VERSION}
CALYCOPIS_ADMINAPI_SCHEMA_PATH=${CALYCOPIS_ADMINAPI_SCHEMA_PATH}
CALYCOPIS_ADMINAPI_SPRING_VERSION=${CALYCOPIS_ADMINAPI_SPRING_VERSION}
CALYCOPIS_ADMINAPI_PYTHON_VERSION=${CALYCOPIS_ADMINAPI_PYTHON_VERSION}
CALYCOPIS_ADMINAPI_SCHEMA_FILE=${CALYCOPIS_ADMINAPI_SCHEMA_FILE}
EOF
fi
