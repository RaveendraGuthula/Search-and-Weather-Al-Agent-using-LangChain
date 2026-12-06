conda create -n langagent python=3.11 -y

conda activate langagent

pip install -r requirements.txt




## explanation

1. Breakdown of each part
Part	Meaning
conda	Calls the Conda package and environment manager.
create	Creates a new virtual environment.
-n	Specifies the environment name.
langagent	Name of your new environment.
python=3.11	Installs Python version 3.11 inside that environment.
-y	Automatically answers Yes to installation confirmations.


# Activation
Step 1: Activate your environment
conda activate langagent

Your terminal changes from:
(base) PS C:\Users\Guthula Naga Raveend>

to:
(langagent) PS C:\Users\Guthula Naga Raveend>




## To create in virtual environment in desired location 
1. Create a dedicated environments folder
Open PowerShell:
mkdir D:\conda_envs


2. Create your environment on D drive
Use -p (or --prefix) instead of -n:
conda create -p D:\conda_envs\langagent python=3.11 -y


Difference:
Option	Purpose
-n langagent	Creates environment in Conda's default environments directory
-p D:\conda_envs\langagent	Creates environment at the exact specified path

3. Activate the environment
conda activate D:\conda_envs\langagent






To run main.py
``` python main.py ```

To run app.py implemented with streamlit ui
``` streamlit run app.py ```
