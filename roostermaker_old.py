'''
Titile: Intermate borrel schedule maker
Authors: Morris Boers & Lisa van Leeuwen & Tim Bruggink
Summary: Reads in a excel file with availibility and returns a borrel schedule for the given days

Instructions: 
The excel file called 'availability.xlsx' is expected to have the following format:
    - column 1: time data 
    - column 2: names of the toppers 
    - column 3 to n: days that should be scheduled, for these columns the numbers indicate the following: 
        - 0: is not available for that day
        - 1: is available for the early shift 
        - 2: is available for the late shift 
        - 3: is available for both shifts 
'''

# Improvements/changes I still want to implement:

import pandas as pd 
from numpy import random 

# read in excel file 
df = pd.read_excel('BorrelCie Availability Q4(1-18).xlsx')

# define global variables 
names = df['Naam']
aantal_borrels = len(df.columns) - 2 
aantal_toppers = len(names)
availability = df.iloc[:, 2:aantal_borrels+2].copy()   
herhaling = 1000 # number of rooster trials created, lower for speed, higher for accuracy

'''
returns an array with toppers that are availble for a specific shift on a specific day
'''
def possible_toppers(shift, day, score, choose_random): 
    possibilities = []
    for idx, topper in enumerate(availability.iloc[:, day]): 
        if topper == 0: 
            continue
        elif topper == 3: 
            possibilities.append([idx, score[0][idx]])
        elif (topper == 1 and (shift == 0 or shift == 1)) or (topper == 2 and (shift == 2 or shift == 3)): 
            if choose_random: 
                possibilities.append([idx, score[0][idx]])
            else: 
                possibilities.insert(0,[idx, score[0][idx]])

    
    random.shuffle(possibilities)
    possibilities.sort(key=lambda x: x[1], reverse=False)

    new_possibilities = []
    for topper in possibilities: 
        new_possibilities.append(topper[0])

    return new_possibilities

'''
returns the borrel schedule 
takes as input the variable choose_random:
    - when true: topper will be picked randomly from the possibilities (random schedule)
    - when false: if a topper is only availble for a specific shift and not the whole day they should be picked above whole day (fixed schedule)
'''

def make_rooster(choose_random):

    best_rooster = None
    best_score = None
    min_x_count = float('inf')  # Initialize with a high value
    max_x_per_day = float('inf') # Initialize with a high value
    max_chips_count = float('inf')

    # Generate multiple roosters and keep track of the one with the minimum 'x' count
    for i in range(herhaling):  # Generate herhaling number of roosters
        print(f"Running iteration {i}") 
         
        # set dataframes
        rooster = pd.DataFrame(0, index=range(5), columns=range(aantal_borrels))  # the (still) empty schedule
        score = pd.DataFrame(0, index=range(aantal_toppers), columns=range(3))  # amount of borrels a person is already scheduled and bhv shifts

        random_columns = list(rooster.columns)
        random.shuffle(random_columns)

        for column in random_columns:
            day = [-1, -1, -1, -1]  # holds who is scheduled on the day
            chips = False  # chips is not assigned
            chips_haler = 0
            for row in range(len(rooster[column])-1):

                # check who is available for the specific shift and day
                possibilities = possible_toppers(row, column, score, choose_random)

                found = False  # a topper is not yet found

                # loop trough everyone that is available for the specific day and shift
                while len(possibilities) > 0:
                    rooster[column] = rooster[column].astype(str)  # Convert the column to object type

                    if choose_random:
                        topper = random.choice(possibilities)
                    else:
                        topper = possibilities[0]

                    # defines a few rules:
                    # 1: topper can't be scheduled more than 3 times
                    # 2: topper can't be scheduled more than once per day
                    # 3: there is at least two weeks between a topper's shift
                    # 4: topper can't be scheduled for BHV more than two times
                    if (score[0][topper] < 4 and 
                        topper not in day and
                        ((column == 0 or (names[topper] not in rooster[column - 1].to_numpy())) and (column == aantal_borrels - 1 or (names[topper] not in rooster[column + 1].to_numpy()))) and
                        ((column == 0 or column == 1 or (names[topper] not in rooster[column - 2].to_numpy())) and (column == aantal_borrels - 1 or column == aantal_borrels - 2 or (names[topper] not in rooster[column + 2].to_numpy()))) and
                        ((row == 1 or row == 3) or ((row == 0 or row == 2) and score[1][topper] <= 1))
                        ):
                        rooster.loc[row, column] = names[topper] # set name in rooster
                        score.loc[topper, 0] += 1
                        # score[0][topper] += 1  # add one day to the score
                        if row == 0:
                            if score[2][topper] == 0:
                                chips = True
                            rooster.loc[4, column] = names[topper]
                            score.loc[topper, 2] += 1
                            # score[2][topper] += 1 # add one to the chips score of the topper
                            chips_haler = topper
                        if row == 1 and (score[2][topper] == 0 or not chips):
                            rooster.loc[4, column] = names[topper]
                            score.loc[topper, 2] += 1
                            score.loc[chips_haler, 2] -= 1
                            # score[2][topper] += 1 # add one to the chips score of the topper
                            # score[2][chips_haler] -= 1 # subtract one to the chips score from the previously plannend topper
                        if (row == 0 or row == 2):
                            score.loc[topper, 1] = score.loc[topper, 1] + 1
                            # score[1][topper] = score[1][topper] + 1 # add one bhv to the score
                            
                        day[row] = topper  # block the day
                        found = True
                        break
                    else:
                        possibilities.remove(topper)  # remove topper from possibilities

                # set a '-1' when no one is available for that shift
                if not found:
                    rooster.loc[row, column] = -1

        # Calculate '-1' count for the current rooster
        x_count = (rooster == -1).sum().sum()
        x_per_day = (rooster == -1).sum(axis=0).max()
        chips_count = (score[2]).max()

        # Update best_rooster if the current one has fewer 'x's
        if x_count < min_x_count or (x_count == min_x_count and (x_per_day < max_x_per_day or x_per_day == max_x_per_day and chips_count < max_chips_count)):
            min_x_count = x_count
            max_x_per_day = x_per_day
            max_chips_count = chips_count
            best_rooster = rooster.copy()
            best_score = score.copy()
    
    final_rooster, final_score = layout(best_rooster, best_score)
    return final_rooster, final_score

def layout(rooster, score):
    # Set day names back for the best_rooster
    rooster.columns = df.columns[2:aantal_borrels + 2].to_numpy()
    score.columns = ['score', 'BHV', 'chips']
    score['name'] = names
    score = score.iloc[:, [3, 0, 1, 2]]
    rooster_transposed = rooster.transpose()
    rooster_transposed = rooster_transposed.iloc[:,[1, 0, 3, 2, 4]]
    rooster_transposed.columns = ['Vroeg', 'Vroeg BHV', 'Laat', 'Laat BHV', 'Chips']
    return rooster_transposed, score
    
def main():
    rooster, score = make_rooster(True)
    rooster.to_excel("rooster.xlsx")
    score.to_excel("score.xlsx")

if __name__ == "__main__":
    main()