# DataBaits

Code to generate DataBaits from Drafty's CS Professors dataset. The code relies on python v3.8 and a couple packages managed using virtual env and the requirements.txt file.

# How DataBaits are Generated and Selected

Either select a DataBait type or one will be randomly chosen.

# Setup and Config the Codebase

###  Python Virtual Env to Manage Code
 
Source: 

https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/

Requirements File:

https://pip.pypa.io/en/stable/reference/requirements-file-format/#requirements-file-format
### Virtual ENV Install

python3 -m pip install --user virtualenv

### Activate Virtual Env

source env/bin/activate

# Docker

The DataBaits API can be converted into a docker image to use as a container.

```
cd databaits-api
docker build --tag databaits-api .
docker run -d -p 5000:5000 databaits-api
```