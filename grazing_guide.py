# How many pounds of forage an animal needs per pound of body weight.

forage_rate = {
    "goats": 0.035, 
    "sheep": 0.03,
    "cattle": 0.025,
    "geese": 0.045
}

PREG_LACTATE = 1.5
JUVENILE = 0.7

# Growing zones and the number of winter weeks that require hay feeding.

growing_zone = {
    1: 32,  
    2: 30,
    3: 28,
    4: 26,
    5: 24,
    6: 20,
    7: 16,
    8: 12,
    9: 8,
    10: 4,
    11: 0,
    12: 0,
    13: 0
}

# Photosynthesis efficiency rates by growing zone.

zone_efficiency = {
    1: 0.40,  
    2: 0.45,
    3: 0.50,
    4: 0.60,
    5: 0.70,
    6: 0.80,
    7: 0.90,
    8: 1.00,
    9: 1.05,
    10: 1.10,
    11: 1.15,
    12: 1.20,
    13: 1.25
}

MAX_WEIGHT = {
    "goats": 400, 
    "sheep": 500, 
    "cattle": 4000, 
    "geese": 50
}

LB_PER_TON = 2000

# Function to standardize outputs through rounding.

def fmt(x):
    return str(int(round(x))) 

def fmt_ton(x):
    return f"{round(x / LB_PER_TON, 2)} tons"

def main():

    while True:
        try:
            while True:
                animal = input("What animal are you grazing on your fields? (goats, sheep, cattle, or geese)\n --> ").strip().lower()
                if animal in ["goats", "sheep", "cattle", "geese"]:
                    break
                else:
                    print("Please enter one of the listed animals.")

            while True:
                try:
                    avg_weight = int(input(
                        "What is the average weight of an animal in your herd in pounds? "
                        f"From 1 to {MAX_WEIGHT[animal]} pounds.\n --> "
                    ))
                    if MAX_WEIGHT[animal] >= avg_weight >= 1:
                        break
                    else:
                        print(f"Answer from 1 to {MAX_WEIGHT[animal]} pounds.")
                except ValueError:
                    print("Please answer using positive whole numbers.")

            while True:
                try:
                    head_count = int(input("How many animals are in your herd?\n --> "))
                    if 10000 >= head_count > 0:
                        break
                    else:
                        print("Answer from 1 to 10000.")
                except ValueError:
                    print("Please answer using positive whole numbers.")

            while True:
                try:
                    juveniles = int(input("How many juvenile animals are in your herd?\n --> "))
                    if juveniles >= 0 and juveniles <= head_count:
                        break
                    elif juveniles > head_count:
                        print("The number of juvenile animals cannot exceed the total herd size.")
                    else:
                        print("Must be zero or more.")
                except ValueError:
                    print("Please answer using whole numbers (0 or greater).")

            if animal == "geese":
                preg_or_lactating = 0
            else:
                while True:
                    try:
                        preg_or_lactating = int(input("How many animals are pregnant or lactating?\n --> "))
                        if preg_or_lactating >= 0 and preg_or_lactating + juveniles <= head_count:
                            break
                        elif (juveniles + preg_or_lactating) > head_count:
                            print("The number of juvenile animals plus pregnant or lactating animals cannot exceed the total herd size.")
                        else:
                            print("Must be zero or more.")
                    except ValueError:
                        print("Please answer using whole numbers (0 or greater).")

            norm_head = head_count - (preg_or_lactating + juveniles)

            forage_needs = (
                norm_head * avg_weight * forage_rate[animal]
                + PREG_LACTATE * preg_or_lactating * avg_weight * forage_rate[animal]
                + JUVENILE * juveniles * avg_weight * forage_rate[animal]
            )

            print(
                f"Your herd has {norm_head} adult animals that are not pregnant or lactating.\n"
                f"Your herd has {preg_or_lactating} adult animals that are pregnant or lactating.\n"
                f"Your herd has {juveniles} juvenile animals.\n"
                f"You need {fmt(forage_needs)} pounds of forage per day to maintain the herd.\n"
                "------------------------------------------------------------------------------------\n"
                "Next, you will source forage through pasture, hay, or a combination of both.\n"
                "We will now calculate forage production and winter length for your area.\n"
            )

            while True:
                try:
                    rainfall = float(input("How many inches of annual rainfall does your area receive (1 to 70)?\n --> "))
                    if 70 >= rainfall > 0:
                        break
                    else:
                        print("Answer from 1 to 70.")
                except ValueError:
                    print("Please answer using positive whole numbers or decimal values.")

            while True:
                try:
                    zone = int(input("What growing zone is your area in?\n --> "))
                    if 1 <= zone <= 13:
                        break
                    else:
                        print("Please enter a growing zone from 1 to 13.")
                except ValueError:
                    print("Please enter a growing zone from 1 to 13.")

            while True:
                try:
                    acres = float(input("How many acres of pasture do you have?\n --> "))
                    if 0 < acres:
                        break
                    else:
                        print("Please answer using positive whole numbers or decimal values.")
                except ValueError:
                    print("Please answer using positive whole numbers or decimal values.")

            while True:
                try:
                    forage_height = float(input("What is the average height of your grass or forage in inches (3 to 40)?\n"))
                    if 3 <= forage_height <= 40:
                        break
                    elif 3 > forage_height > 0:
                        print("Do not graze below 3 inches. This can cause overgrazing and parasite issues.")
                    else:
                        print("Enter a positive number at or above 3 and less than or equal to 40.")
                except ValueError:
                    print("Please answer using positive whole numbers or decimal values.")

            # Constants

            FORAGE_LB_PER_INCH_PER_ACRE = 200
            RAIN_INCH_PER_ACRE_LB = 150
            UTILIZED_FORAGE = 0.5

            # Season Length

            winter = growing_zone[zone]
            grazing_weeks = 52 - winter

            # Standing Forage

            standing_lb_per_acre = forage_height * FORAGE_LB_PER_INCH_PER_ACRE
            total_standing_forage = standing_lb_per_acre * acres * UTILIZED_FORAGE

            # Regrowth

            yearly_regrowth_per_acre = rainfall * RAIN_INCH_PER_ACRE_LB * zone_efficiency[zone]
            usable_yearly_regrowth = yearly_regrowth_per_acre * acres * UTILIZED_FORAGE

            # Animal Forage Demand

            forage_needs_weekly = forage_needs * 7
            grazing_supply_total = total_standing_forage + usable_yearly_regrowth
            grazing_demand_total = forage_needs_weekly * grazing_weeks

            # Forage Balance

            winter_forage = winter * forage_needs_weekly

            surplus_forage = max(0, grazing_supply_total - grazing_demand_total)
            deficit_forage = max(0, grazing_demand_total - grazing_supply_total)
            surplus_hay_after_winter =  max(0, surplus_forage - winter_forage)
            winter_hay_needed = max(0, winter_forage - surplus_forage)
            hay_buy_total = deficit_forage + winter_hay_needed


            if grazing_supply_total >= grazing_demand_total:
                print("-----------------------------------------------------------------")
                print("You have enough forage for your herd to last the grazing period.")
                print("-----------------------------------------------------------------")
            else:
                print("-----------------------------------------------------------------")
                print("You do not have enough forage for your herd to last the grazing period.")
                print("-----------------------------------------------------------------")

            print(f"You have {fmt_ton(total_standing_forage)} of standing forage.")
            print(f"You have {fmt_ton(usable_yearly_regrowth)} of usable yearly forage regrowth.")
            print(f"You have {fmt_ton(grazing_supply_total)} of total available yearly forage.")
            print(f"You have {fmt_ton(grazing_demand_total)} of yearly grazing demand.")
            print(f"\nYour winter lasts {winter} weeks.")
            print(f"Winter hay requirement: {fmt_ton(winter_forage)}")

            # Deficit and Surplus
            if surplus_forage > 0:
                print(f"You have {fmt_ton(surplus_forage)} of surplus forage that can be harvested as hay.")
            elif deficit_forage > 0:
                print(f"You have a grazing deficit of {fmt_ton(deficit_forage)} that must be supplemented.")
            else:
                print("You break even for the grazing period (no surplus or deficit).")
                
            # Yearly Hay
            if hay_buy_total > 0:
                if winter > 0:
                    print(f"\nIn total you need to buy {fmt_ton(hay_buy_total)} of hay to cover grazing deficits and winter.")
                else:
                    print(f"\nIn total you need to buy {fmt_ton(hay_buy_total)} of hay to cover the yearly deficit.")
            else:
                print("\nYou do not need to buy hay based on these inputs.")

            # Animal Care Info
            while True:
                animal_info = (input("----------------------------------------------------------------------------------\n"
                                     "What animal do you want tips on raising? Type goats, sheep, cattle, or geese.\n --> ")).strip().lower()
                if animal_info in ["goats", "sheep", "cattle", "geese"]:
                    break
                else:
                    print("Please enter one of the listed animals.")
                
            if animal_info == "goats":
                print(
                    "Goats are efficient browsers and can eat almost any type of forage, including weeds, grasses, shrubs, trees, and vines.\n"
                    "They are more prone to parasites than sheep and cattle and are also known for being mischievous and capable of causing damage.\n"
                    "Be sure to provide rotational pasture, a mineral block, adequate shelter, and fresh water daily."
                    )
            elif animal_info == "sheep":
                print(
                    "Sheep are grazers, much like cattle, and primarily prefer grasses.\n"
                    "They are less mischievous than goats and tend to be slightly more resistant to parasites.\n"
                    "Like goats, they require rotational pasture, fresh water, and access to a mineral block."
                    )
            elif animal_info == "cattle":
                print(
                    "Cattle are the largest and sturdiest of the group.\n"
                    "Despite their size, they still require proper care, including large amounts of fresh water, rotational pasture, and access to a mineral block.\n"
                    "Cattle are large but not immune to predators especially juvenile, pregnant or lactating animals."
                    )
            elif animal_info == "geese":
                print(
                    "Geese are feisty and territorial birds that graze efficiently on pasture.\n"
                    "They generally suffer less from parasites than ruminants but still benefit from pasture rotation.\n"
                    "Geese can develop bumblefoot, a foot infection, so be sure to keep pastures clear of sharp or hazardous debris and provide clean water.\n"
                    "Also geese in the winter need their hay chopped up and soaked in water to prevent crop impaction."
                    )
                
            # Qutting Logic
            menu = (input("--------------------------------------------------------------------------------------------------------\n"
                          "Thank you for using the Grazing Guide! Press q to quit or any other key to do another calculation!\n --> ")).strip().lower()
            if menu == "q":
                break   

        except (EOFError, KeyboardInterrupt):
            print("Exiting Grazing Guide. See you soon!")
            break        

if __name__ == "__main__":
    main()
