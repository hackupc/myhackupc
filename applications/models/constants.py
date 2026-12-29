from datetime import datetime
from app import hackathon_variables

APP_PENDING = "P"
APP_REJECTED = "R"
APP_INVITED = "I"
APP_LAST_REMIDER = "LR"
APP_CONFIRMED = "C"
APP_CANCELLED = "X"
APP_ATTENDED = "A"
APP_EXPIRED = "E"
APP_DUBIOUS = "D"
APP_INVALID = "IV"
APP_BLACKLISTED = "BL"
APP_DISCARDED = "DC"

PENDING_TEXT = "Under review"
DUBIOUS_TEXT = "Dubious"
BLACKLIST_TEXT = "Blacklisted"
DISCARDED_TEXT = "Discarded"
STATUS = [
    (APP_PENDING, PENDING_TEXT),
    (APP_REJECTED, "Wait listed"),
    (APP_INVITED, "Invited"),
    (APP_LAST_REMIDER, "Last reminder"),
    (APP_CONFIRMED, "Confirmed"),
    (APP_CANCELLED, "Cancelled"),
    (APP_ATTENDED, "Attended"),
    (APP_EXPIRED, "Expired"),
    (APP_DUBIOUS, DUBIOUS_TEXT),
    (APP_INVALID, "Invalid"),
    (APP_BLACKLISTED, BLACKLIST_TEXT),
    (APP_DISCARDED, DISCARDED_TEXT),
]

NO_ANSWER = "NA"
MALE = "M"
FEMALE = "F"
NON_BINARY = "NB"
GENDER_OTHER = "X"

GENDERS = [
    (NO_ANSWER, "Prefer not to answer"),
    (MALE, "Male"),
    (FEMALE, "Female"),
    (NON_BINARY, "Non-binary"),
    (GENDER_OTHER, "Prefer to self-describe"),
]

D_SELECT = ""
D_NONE = "None"
D_VEGETARIAN = "Vegetarian"
D_VEGAN = "Vegan"
# D_NO_PORK = 'No pork'
D_GLUTEN_FREE = "Gluten-free"
D_OTHER = "Others"

DIETS = [
    (D_SELECT, "- Select a diet -"),
    (D_NONE, "No requirements"),
    (D_VEGETARIAN, "Vegetarian"),
    (D_VEGAN, "Vegan"),
    # (D_NO_PORK, 'No pork'),
    (D_GLUTEN_FREE, "Gluten-free"),
    (D_OTHER, "Others"),
]

T_SELECT = ""
T_XXS = "XXS"
T_XS = "XS"
T_S = "S"
T_M = "M"
T_L = "L"
T_XL = "XL"
T_XXL = "XXL"
T_XXXL = "XXXL"

TSHIRT_SIZES = [
    (T_SELECT, "- Select a t-shirt size -"),
    (T_XS, "Unisex - XS"),
    (T_S, "Unisex - S"),
    (T_M, "Unisex - M"),
    (T_L, "Unisex - L"),
    (T_XL, "Unisex - XL"),
    (T_XXL, "Unisex - XXL"),
    (T_XXXL, "Unisex - XXXL"),
]

DEFAULT_TSHIRT_SIZE = T_SELECT

ATTENDANCE = [(0, "Friday"), (1, "Saturday"), (2, "Sunday")]

ST_SECONDARY = "SECONDARY"
ST_VOCATIONAL = "VOCATIONAL"
ST_BACHELOR = "BACHELOR"
ST_MASTER = "MASTER"
ST_OTHER = "OTHER"

KIND_STUDIES = [
    (ST_SECONDARY, "Secondary Education - Baccalaureate"),
    (ST_VOCATIONAL, "Vocational Training (FP)"),
    (ST_BACHELOR, "Bachelor’s Degree"),
    (ST_MASTER, "Master’s Degree"),
    (ST_OTHER, "Other"),
]

HACK_NAME = getattr(hackathon_variables, "HACKATHON_NAME", "HackAssistant")
# Keys are stored in the DB (which_hack); never reuse or renumber them.
# Key 1 (2021) was merged into key 0 ("2021 or before"). There was no 2020 edition.
PREVIOUS_HACKS_YEARS = [
    (0, None),
    (2, "2022"),
    (3, "2023"),
    (4, "2024"),
    (5, "2025"),
    (6, "2026"),
]

PREVIOUS_HACKS_VOLUNTEER = [
    (key, "%s %s" % (HACK_NAME, year or "2021 o anterior"))
    for key, year in PREVIOUS_HACKS_YEARS
]

PREVIOUS_HACKS_MENTOR = [
    (key, "%s %s" % (HACK_NAME, year or "2021 or before"))
    for key, year in PREVIOUS_HACKS_YEARS
]

YEARS = [
    (int(size), size) for size in ("2026 2027 2028 2029 2030 2031 2032 2033".split(" "))
]
# Graduation month is only asked when graduating in this year
GRADUATION_MONTH_YEAR = 2026
MONTHS = [
    (1, "January"),
    (2, "February"),
    (3, "March"),
    (4, "April"),
    (5, "May"),
    (6, "June"),
    (7, "July"),
    (8, "August"),
    (9, "September"),
    (10, "October"),
    (11, "November"),
    (12, "December"),
]
DEFAULT_YEAR = datetime.now().year + 1
# Dropdown choices with an empty first option, so the applicant must pick one
YEARS_SELECT = [("", "Select your graduation year")] + YEARS
MONTHS_SELECT = [("", "Select your graduation month")] + MONTHS

# Keys are stored in the DB (discover); never reuse or renumber them.
DISCOVER = [
    (1, "HackUPC's social media"),
    (2, "Through your university (social media, emails...)"),
    (3, "Friends"),
    (4, "Posters"),
    (5, "Other hackathons"),
    (6, "Online ads"),
    (7, "Past editions"),
    (8, "Other"),
]
DISCOVER_MAX_CHOICES = 3

OCC_WORKING = "WORKING"
OCC_STUDYING = "STUDYING"
OCC_BOTH = "BOTH"

OCCUPATIONS = [
    (OCC_WORKING, "Working"),
    (OCC_STUDYING, "Studying"),
    (OCC_BOTH, "Both"),
]

ENGLISH_LEVEL = [(i, str(i)) for i in range(1, 5 + 1)]

DUBIOUS_NONE = "OK"
DUBIOUS_CV = "INVALID_CV"
DUBIOUS_GRADUATION_YEAR = "LATE_GRAD"
DUBIOUS_NOT_STUDENT = "NOT_STUDENT"
DUBIOUS_SCHOOL = "INVALID_SCHOOL"
DUBIOUS_OTHER = "OTHER"

DUBIOUS_TYPES = [
    (DUBIOUS_NONE, "Not dubious"),
    (DUBIOUS_CV, "Invalid CV"),
    (DUBIOUS_GRADUATION_YEAR, "Invalid graduation year"),
    (DUBIOUS_NOT_STUDENT, "Not a student"),
    (DUBIOUS_SCHOOL, "Invalid school"),
    (DUBIOUS_OTHER, "Other"),
]
