'''
Borrel Roostermaker gemaakt door Maarten van Sluijs

Om te gebruiken dien je de FILE_NAME hieronder aan te passen naar het juiste bestand.
Dit bestand begint met een "Naam" kolom, en de rest zijn shifts.
Velden in shift kolommen hebben de volgende waardes (gebruik ctrl+h om dit aan te passen):
    0: Not available
    1: Early shift
    2: Late shift
    3: Both

Als een rooster gemaakt is even de stats checken voor de verdeling, en de chips kolom toevoegen.
'''

import pandas as pd
import numpy as np
import random

# TODO: Maybe add date checking for the MIN_DISTANCE instead of just shift distance


FILE_NAME: str = "BorrelCie_Availability_Q4.xlsx"
MAX_SHIFTS: int = 3
MAX_BHV: int = 2
MIN_DISTANCE = 1



# Class defining a person
class Person:

    def __init__(self, name: str):
        self.name = name
        self.availabilities = []
        self.bhv_shifts = 0
        self.shifts = 0
        
    def __str__(self):
        return f"{self.name}: bhv({self.bhv_shifts}): avails:({self.availabilities})"
    
    def update_availabilities(self, row, column):

        # Update BHV counter
        if column % 2 == 1:
            self.bhv_shifts += 1
        self.shifts += 1

        # Add the picked shift to the shifts to be removed
        removed_shifts = [(row, column)]
        
        # Loop through all availabilities
        for availability in self.availabilities:
            
            # check if availability violates bounds
            # check if bhv limit is reached
            if self.bhv_shifts >= MAX_BHV and availability[1] % 2 == 1:
                removed_shifts.append(availability)

            if availability[0] in range(row-MIN_DISTANCE, row+MIN_DISTANCE+1):
                removed_shifts.append(availability)

        # Remove shifts to be removed
        self.availabilities = [availability for availability in self.availabilities if availability not in removed_shifts]        

# Class defining the schedule
class Schedule:
    def __init__(self, empty_schedule: np.ndarray, forms_output: pd.DataFrame):
        self.schedule = empty_schedule
        self.forms_output = forms_output
        self.dates = list(forms_output.columns.values)
        
    def to_excel(self, people=None):
        writer = pd.ExcelWriter('rooster.xlsx')

        # Write the schedule to a sheet
        df_schedule = pd.DataFrame(self.schedule, columns=["Early", "Early BHV", "Late", "Late BHV"])
        df_schedule.set_index(pd.Index(self.dates), inplace=True)
        df_schedule.to_excel(writer, sheet_name="schedule")

        # Write the people stats to a sheet
        if people is not None:
            people_data = {}

            for person in people:
                people_data[person.name] = [person.shifts, person.bhv_shifts]
            df_people = pd.DataFrame.from_dict(people_data, orient="index", columns=["Number of shifts", "Number of BHV shifts"])
            df_people.to_excel(writer, sheet_name="stats")

        # Write the forms output to a sheet
        self.forms_output.to_excel(writer, sheet_name="forms_output")

        writer.close()






# Creates a list of people's availabilities based on the original dataset
def get_people(data: pd.DataFrame) -> list[Person]:
    people = []

    # For each person in the data
    for name, series in data.iterrows():
        person = Person(str(name))

        # For each of the possible shifts
        for index, date in enumerate(series):

            # If they're available early add to availabilities
            if date == 1 or date == 3:
                person.availabilities.append((index, 0))
                person.availabilities.append((index, 1))
            # If they're available late add to availabilities
            if date == 2 or date == 3:
                person.availabilities.append((index, 2))
                person.availabilities.append((index, 3))

        people.append(person)

    return people


# Creates a dict of number of availabilities per shift based on the list of people
def get_shifts(people: list[Person]) -> dict[str,int]:
    
    shifts = {}
    # Loop through the people
    for person in people:

        # Loop through the possible shifts of each person
        for shift in person.availabilities:

            # If shift already in shifts, increment one
            if str(shift) in shifts:
                shifts[str(shift)] += 1
            # Else add it and set to one
            else:
                shifts[str(shift)] = 1
    return shifts


# Convert the string tuple to ints for indexing
def shift_to_coords(shift: str) -> tuple[int, int]:
    row = shift.split(",")[0][1:]
    column = shift.split(",")[1][1:-1]
    return int(row), int(column)


def remove_shift(people: list[Person], row: int, column: int):
    for person in people:
        if (row, column) in person.availabilities:
            person.availabilities.remove((row, column))


def fill_schedule(
        schedule: Schedule, 
        people: list[Person], 
        shifts: dict[str,int]
        ):
    
    # Assign the person to the max_shifts with the least available people
    for _ in range(MAX_SHIFTS):

        # Sort the list of people
        people.sort(key=lambda x: len(x.availabilities))

        # Take the first person, give them their max_shifts, starting with shifts that few people can do
        for person in people:
            
            # Check if there are empty shifts still
            if not np.any(schedule.schedule == None):
                print(f"Filled all spots in the schedule, exiting...")
                break

            # Collect the person specific shifts from the shifts dict
            person_shifts = {str(shift):shifts[str(shift)] for shift in person.availabilities}

            # Check if there are still shifts to be filled by this person
            if len(person.availabilities) == 0:
                print(f"{person.name} has no availabilities left, continuing...")
                continue
            
            # Pick a shift from the set of hardest to fill shifts
            chosen_shift = random.choice([shift for shift, options in person_shifts.items() if options == min(person_shifts.values())])
            row, column = shift_to_coords(chosen_shift)

            # Update the schedule
            schedule.schedule[row][column] = person.name

            # Update the person's availabilities and remove shift from the others
            person.update_availabilities(row, column)
            remove_shift(people, row, column)
            
            shifts = get_shifts(people)


def create_schedule():

    # Read in the availability data
    df = pd.read_excel(FILE_NAME)
    num_drinks = len(df.columns) - 1
    df = df.set_index("Naam")

    # Create an empty schedule
    empty_schedule = np.array([[None, None, None, None] for _ in range(num_drinks)])
    schedule = Schedule(empty_schedule, df)

    # Construct people
    people = get_people(df)
    
    # For each shift, find the number of people that can fill it
    shifts = get_shifts(people) 

    # Fill the schedule
    fill_schedule(schedule, people, shifts)

    # Export the schedule
    schedule.to_excel(people=people)

if __name__ == "__main__":
    create_schedule()