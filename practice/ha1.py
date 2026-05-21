event_ids = [
    "MX100",
    "PUMP7",
    "MX100",
    "VALVE2",
    "PUMP7",
    "COMP9"
]

# return the first machine ID that appears exactly once.
# If no machine ID appears exactly once, return None.

def find_first_unique_id(event_ids):

    first_unique = None
    uniques = set()
    for event_id in event_ids:

        # If event is in uniques, it is definitely NOT unique
        if event_id in uniques:
            if first_unique == event_id:
                first_unique = None
            
        # If it is NOT, then it MIGHT be unique
        else:
            if first_unique == None:
                first_unique = event_id  # record it 
            uniques.add(event_id)

    return first_unique

if __name__ == '__main__':
    print(find_first_unique_id(event_ids))
            