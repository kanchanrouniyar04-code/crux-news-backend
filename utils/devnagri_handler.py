import re

import nepali_datetime


def devnagri_num_mapper(num):
    nums = list(str(num))
    num_map_list = { 
        "०":0,
        "१":1,
        "२":2,
        "३":3,
        "४":4,
        "५":5,
        "६":6,
        "७":7,
        "८":8,
        "९":9,
    }
    
    english_num = []
    for n in nums:
        if n in num_map_list:
            # print(num_map_list[n])
            english_num.append(num_map_list[n])
        else:
            print("Only int allowed")
            return -1
    english_num_int = int("".join([str(digit) for digit in english_num]))
    return english_num_int

def nepali_month_mapper(month):
    month = str(month)
    nepali_month_map = {
        "बैशाख": 1,
        "जेठ": 2,
        "असार": 3,
        "साउन": 4,
        "भदौ": 5,
        "असोज": 6,
        "कार्तिक": 7,
        "मंसिर": 8,
        "पुष": 9,
        "माघ": 10,
        "फाल्गुण": 11,
        "चैत्र": 12,
    }
    return nepali_month_map[month] if month in nepali_month_map else -1


def get_english_date(text):
    # ६ साउन २०८२, मङ्गलवार We can ignore day
    nepali_months = "बैशाख|जेठ|असार|साउन|भदौ|असोज|कार्तिक|मंसिर|पुष|माघ|फाल्गुण|चैत्र"
    pattern = (
        rf"([\d०१२३४५६७८९]+)\s+({nepali_months})\s+([\d०१२३४५६७८९]+),?\s*([\u0900-\u097F]*)"
    )

    match = re.search(pattern, text)

    if match:
        day_dev, month_nep, year_dev, weekday = match.groups()
        date  = devnagri_num_mapper(day_dev)
        month = nepali_month_mapper(month_nep)
        year  = devnagri_num_mapper(year_dev)

        return nepali_datetime.date(year, month, date).to_datetime_date()
