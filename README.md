This is a small script that builds a borrel shift schedule from the forms output excel. Note that the old and new version are given here, and that the new version is better!

### Installation
---
To install this project you can either download or clone it from here and save it anywhere on your machine. Then open your terminal (either in an editor like VSCode, or the command prompt) and navigate to the project. In the project run the following commands:

```sh
python -m venv env                 # Creates a virtual environment
./env/Scripts/activate             # Activates the virtual environment 
pip install -r requirements.txt    # Installs the dependencies into the environment
```
Note that it's possible for you to get an execution policy error on the second command. If this is the case run the following first:
```sh
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```
### Usage
---
Instructions to use the script are in the roostermaker.py file. In short: 
- make sure that the excel file is there, named correctly, and modified to fit the encoding of the shifts as explained in the comment.
- you can edit the variables listed at the top of the script (i.e. MAX_SHIFTS, MAX_BHV, MIN_DISTANCE, and FILE_NAME) to customize the script to your use.
Once that is done you only need to run
```sh
python roostermaker.py
```
and it should create an output for you.


If there are any questions or comments feel free to let me know, either in an issue here or through other means.
