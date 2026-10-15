# PowerShell script to generate agronomic schedules and nutrient benchmarks
$ErrorActionPreference = "Stop"

$workspaceRoot = "d:\University Academics\Semester 2.5\AgriTech - Zybots"
$dataPath = Join-Path $workspaceRoot "Data"
$phase1Step2Path = Join-Path $dataPath "Phase 1\Step 2"

# -------------------------------------------------------------
# 1. RRDI Rice Fertilizer Schedules
# -------------------------------------------------------------
$rrdiSchedules = @(
    # Intermediate & Dry Zone Irrigated
    @{
        "zone_condition" = "intermediate_dry_zone_irrigated"
        "zone_name_en" = "Intermediate and Dry Zone (Irrigated Paddy)"
        "zone_name_si" = "අන්තර්මැදි සහ වියළි කලාපය (වාරිජල සම්පාදනය යටතේ)"
        "zone_name_ta" = "இடை மற்றும் உலர் வலயம் (நீர்ப்பாசன நிலைமைகள்)"
        "applicable_districts" = @("Anuradhapura", "Polonnaruwa", "Monaragala", "Hambantota", "Mullaitivu", "Jaffna", "Kurunegala", "Mannar", "Puttalam", "Trincomalee", "Kilinochchi", "Badulla", "Kandy (Minipe, Ududumbara, Panwila, Medadumbara, Kundasale, Pathahewaheta, Delthota)", "Nuwara Eliya (Hanguranketha, Walapane)", "Ratnapura (Embilipitiya, Kolonna, Balangoda, Imbulpe, Weligepola)", "Matara (Hakmana, Kirinda, Devinuwara, Dikwella, Thihagoda, Kamburupitiya)", "Matale (Except Yatawatta, Ukuwela)")
        "cultivar_duration" = "3_month"
        "recommended_varieties" = @("Bg 300", "Bg 310", "Bw 367", "At 306", "At 307", "At 308")
        "total_requirements_kg_per_ha" = @{ "urea" = 225; "tsp" = 55; "mop" = 60; "zinc_sulphate" = 5 }
        "split_applications" = @(
            @{ "stage" = "basal"; "timing_weeks" = 0; "timing_description" = "Basic / Land Preparation"; "urea_kg_ha" = 0; "tsp_kg_ha" = 55; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 5 },
            @{ "stage" = "top_dressing_1"; "timing_weeks" = 2; "timing_description" = "2 Weeks after establishment"; "urea_kg_ha" = 50; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "top_dressing_2"; "timing_weeks" = 4; "timing_description" = "4 Weeks after establishment"; "urea_kg_ha" = 75; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "panicle_initiation"; "timing_weeks" = 6; "timing_description" = "6 Weeks (Panicle Initiation)"; "urea_kg_ha" = 65; "tsp_kg_ha" = 0; "mop_kg_ha" = 35; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "heading"; "timing_weeks" = 7; "timing_description" = "7 Weeks (Heading)"; "urea_kg_ha" = 35; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 }
        )
    },
    @{
        "zone_condition" = "intermediate_dry_zone_irrigated"
        "zone_name_en" = "Intermediate and Dry Zone (Irrigated Paddy)"
        "zone_name_si" = "අන්තර්මැදි සහ වියළි කලාපය (වාරිජල සම්පාදනය යටතේ)"
        "zone_name_ta" = "இடை மற்றும் உலர் வலயம் (நீர்ப்பாசன நிலைமைகள்)"
        "applicable_districts" = @("Anuradhapura", "Polonnaruwa", "Monaragala", "Hambantota", "Mullaitivu", "Jaffna", "Kurunegala", "Mannar", "Puttalam", "Trincomalee", "Kilinochchi", "Badulla")
        "cultivar_duration" = "3.5_month"
        "recommended_varieties" = @("Bg 352", "Bg 357", "Bg 358", "Bg 359", "Bg 360", "Bw 364", "At 362")
        "total_requirements_kg_per_ha" = @{ "urea" = 225; "tsp" = 55; "mop" = 60; "zinc_sulphate" = 5 }
        "split_applications" = @(
            @{ "stage" = "basal"; "timing_weeks" = 0; "timing_description" = "Basic / Land Preparation"; "urea_kg_ha" = 0; "tsp_kg_ha" = 55; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 5 },
            @{ "stage" = "top_dressing_1"; "timing_weeks" = 2; "timing_description" = "2 Weeks after establishment"; "urea_kg_ha" = 50; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "top_dressing_2"; "timing_weeks" = 4; "timing_description" = "4 Weeks after establishment"; "urea_kg_ha" = 75; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "panicle_initiation"; "timing_weeks" = 6; "timing_description" = "6 Weeks (Panicle Initiation)"; "urea_kg_ha" = 65; "tsp_kg_ha" = 0; "mop_kg_ha" = 35; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "heading"; "timing_weeks" = 8; "timing_description" = "8 Weeks (Heading)"; "urea_kg_ha" = 35; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 }
        )
    },
    @{
        "zone_condition" = "intermediate_dry_zone_irrigated"
        "zone_name_en" = "Intermediate and Dry Zone (Irrigated Paddy)"
        "zone_name_si" = "අන්තර්මැදි සහ වියළි කලාපය (වාරිජල සම්පාදනය යටතේ)"
        "zone_name_ta" = "இடை மற்றும் உலர் வலயம் (நீர்ப்பாசன நிலைமைகள்)"
        "applicable_districts" = @("Anuradhapura", "Polonnaruwa", "Monaragala", "Hambantota", "Mullaitivu", "Jaffna", "Kurunegala", "Mannar", "Puttalam", "Trincomalee", "Kilinochchi", "Badulla")
        "cultivar_duration" = "4_month"
        "recommended_varieties" = @("Bg 403", "Bg 406", "Bg 450", "Bg 379/2", "At 405")
        "total_requirements_kg_per_ha" = @{ "urea" = 225; "tsp" = 55; "mop" = 60; "zinc_sulphate" = 5 }
        "split_applications" = @(
            @{ "stage" = "basal"; "timing_weeks" = 0; "timing_description" = "Basic / Land Preparation"; "urea_kg_ha" = 0; "tsp_kg_ha" = 55; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 5 },
            @{ "stage" = "top_dressing_1"; "timing_weeks" = 2; "timing_description" = "2 Weeks after establishment"; "urea_kg_ha" = 50; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "top_dressing_2"; "timing_weeks" = 4; "timing_description" = "4 Weeks after establishment"; "urea_kg_ha" = 75; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "panicle_initiation"; "timing_weeks" = 7; "timing_description" = "7 Weeks (Panicle Initiation)"; "urea_kg_ha" = 65; "tsp_kg_ha" = 0; "mop_kg_ha" = 35; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "heading"; "timing_weeks" = 9; "timing_description" = "9 Weeks (Heading)"; "urea_kg_ha" = 35; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 }
        )
    },
    # Intermediate & Dry Zone Rainfed
    @{
        "zone_condition" = "intermediate_dry_zone_rainfed"
        "zone_name_en" = "Intermediate and Dry Zone (Rainfed Paddy)"
        "zone_name_si" = "අන්තර්මැදි සහ වියළි කලාපය (වැසිජල සම්පාදනය යටතේ)"
        "zone_name_ta" = "இடை மற்றும் உலர் வலயம் (மானாவாரி நிலைமைகள்)"
        "applicable_districts" = @("Anuradhapura", "Polonnaruwa", "Monaragala", "Hambantota", "Mullaitivu", "Jaffna", "Kurunegala", "Mannar", "Puttalam", "Vavuniya", "Ampara", "Batticaloa", "Trincomalee", "Kilinochchi", "Badulla")
        "cultivar_duration" = "3_month"
        "recommended_varieties" = @("Bg 300", "Bg 310", "Bw 367", "At 306", "At 307")
        "total_requirements_kg_per_ha" = @{ "urea" = 175; "tsp" = 35; "mop" = 50; "zinc_sulphate" = 5 }
        "split_applications" = @(
            @{ "stage" = "basal"; "timing_weeks" = 0; "timing_description" = "Basic / Land Preparation"; "urea_kg_ha" = 0; "tsp_kg_ha" = 35; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 5 },
            @{ "stage" = "top_dressing_1"; "timing_weeks" = 2; "timing_description" = "2 Weeks after establishment"; "urea_kg_ha" = 30; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "top_dressing_2"; "timing_weeks" = 4; "timing_description" = "4 Weeks after establishment"; "urea_kg_ha" = 65; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "panicle_initiation"; "timing_weeks" = 6; "timing_description" = "6 Weeks (Panicle Initiation)"; "urea_kg_ha" = 50; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "heading"; "timing_weeks" = 7; "timing_description" = "7 Weeks (Heading)"; "urea_kg_ha" = 30; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 }
        )
    },
    @{
        "zone_condition" = "intermediate_dry_zone_rainfed"
        "zone_name_en" = "Intermediate and Dry Zone (Rainfed Paddy)"
        "zone_name_si" = "අන්තර්මැදි සහ වියළි කලාපය (වැසිජල සම්පාදනය යටතේ)"
        "zone_name_ta" = "இடை மற்றும் உலர் வலயம் (மானாவாரி நிலைமைகள்)"
        "applicable_districts" = @("Anuradhapura", "Polonnaruwa", "Monaragala", "Hambantota", "Mullaitivu", "Jaffna", "Kurunegala", "Mannar", "Puttalam", "Vavuniya", "Ampara", "Batticaloa", "Trincomalee", "Kilinochchi", "Badulla")
        "cultivar_duration" = "3.5_month"
        "recommended_varieties" = @("Bg 352", "Bg 357", "Bg 358", "Bw 364", "At 362")
        "total_requirements_kg_per_ha" = @{ "urea" = 175; "tsp" = 35; "mop" = 50; "zinc_sulphate" = 5 }
        "split_applications" = @(
            @{ "stage" = "basal"; "timing_weeks" = 0; "timing_description" = "Basic / Land Preparation"; "urea_kg_ha" = 0; "tsp_kg_ha" = 35; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 5 },
            @{ "stage" = "top_dressing_1"; "timing_weeks" = 2; "timing_description" = "2 Weeks after establishment"; "urea_kg_ha" = 30; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "top_dressing_2"; "timing_weeks" = 4; "timing_description" = "4 Weeks after establishment"; "urea_kg_ha" = 65; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "panicle_initiation"; "timing_weeks" = 6; "timing_description" = "6 Weeks (Panicle Initiation)"; "urea_kg_ha" = 50; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "heading"; "timing_weeks" = 8; "timing_description" = "8 Weeks (Heading)"; "urea_kg_ha" = 30; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 }
        )
    },
    @{
        "zone_condition" = "intermediate_dry_zone_rainfed"
        "zone_name_en" = "Intermediate and Dry Zone (Rainfed Paddy)"
        "zone_name_si" = "අන්තර්මැදි සහ වියළි කලාපය (වැසිජල සම්පාදනය යටතේ)"
        "zone_name_ta" = "இடை மற்றும் உலர் வலயம் (மானாவாரி நிலைமைகள்)"
        "applicable_districts" = @("Anuradhapura", "Polonnaruwa", "Monaragala", "Hambantota", "Mullaitivu", "Jaffna", "Kurunegala", "Mannar", "Puttalam", "Vavuniya", "Ampara", "Batticaloa", "Trincomalee", "Kilinochchi", "Badulla")
        "cultivar_duration" = "4_month"
        "recommended_varieties" = @("Bg 403", "Bg 406", "Bg 450", "Bg 379/2")
        "total_requirements_kg_per_ha" = @{ "urea" = 175; "tsp" = 35; "mop" = 50; "zinc_sulphate" = 5 }
        "split_applications" = @(
            @{ "stage" = "basal"; "timing_weeks" = 0; "timing_description" = "Basic / Land Preparation"; "urea_kg_ha" = 0; "tsp_kg_ha" = 35; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 5 },
            @{ "stage" = "top_dressing_1"; "timing_weeks" = 2; "timing_description" = "2 Weeks after establishment"; "urea_kg_ha" = 30; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "top_dressing_2"; "timing_weeks" = 4; "timing_description" = "4 Weeks after establishment"; "urea_kg_ha" = 65; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "panicle_initiation"; "timing_weeks" = 7; "timing_description" = "7 Weeks (Panicle Initiation)"; "urea_kg_ha" = 50; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "heading"; "timing_weeks" = 9; "timing_description" = "9 Weeks (Heading)"; "urea_kg_ha" = 30; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 }
        )
    },
    # Wet Zone Irrigated
    @{
        "zone_condition" = "wet_zone_irrigated"
        "zone_name_en" = "Wet Zone (Irrigated Paddy)"
        "zone_name_si" = "තෙත් කලාපය (වාරිජල සම්පාදනය යටතේ)"
        "zone_name_ta" = "ஈர வலயம் (நீர்ப்பாசன நிலைமைகள்)"
        "applicable_districts" = @("Kegalle", "Gampaha", "Colombo", "Galle", "Kalutara", "Matale (Yatawaththa, Ukuwela)", "Kandy (Wet zone parts)", "Nuwara Eliya (Wet zone parts)", "Matara (Wet zone parts)", "Ratnapura (Wet zone parts)")
        "cultivar_duration" = "3_month"
        "recommended_varieties" = @("Bg 300", "Bw 367", "Ld 365")
        "total_requirements_kg_per_ha" = @{ "urea" = 140; "tsp" = 35; "mop" = 50; "zinc_sulphate" = 5 }
        "split_applications" = @(
            @{ "stage" = "basal"; "timing_weeks" = 0; "timing_description" = "Basic / Land Preparation"; "urea_kg_ha" = 0; "tsp_kg_ha" = 35; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 5 },
            @{ "stage" = "top_dressing_1"; "timing_weeks" = 2; "timing_description" = "2 Weeks after establishment"; "urea_kg_ha" = 20; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "top_dressing_2"; "timing_weeks" = 4; "timing_description" = "4 Weeks after establishment"; "urea_kg_ha" = 55; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "panicle_initiation"; "timing_weeks" = 6; "timing_description" = "6 Weeks (Panicle Initiation)"; "urea_kg_ha" = 45; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "heading"; "timing_weeks" = 7; "timing_description" = "7 Weeks (Heading)"; "urea_kg_ha" = 20; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 }
        )
    },
    @{
        "zone_condition" = "wet_zone_irrigated"
        "zone_name_en" = "Wet Zone (Irrigated Paddy)"
        "zone_name_si" = "තෙත් කලාපය (වාරිජල සම්පාදනය යටතේ)"
        "zone_name_ta" = "ஈர வலயம் (நீர்ப்பாசன நிலைமைகள்)"
        "applicable_districts" = @("Kegalle", "Gampaha", "Colombo", "Galle", "Kalutara")
        "cultivar_duration" = "3.5_month"
        "recommended_varieties" = @("Bg 352", "Bw 364", "Ld 365", "Ld 368")
        "total_requirements_kg_per_ha" = @{ "urea" = 140; "tsp" = 35; "mop" = 50; "zinc_sulphate" = 5 }
        "split_applications" = @(
            @{ "stage" = "basal"; "timing_weeks" = 0; "timing_description" = "Basic / Land Preparation"; "urea_kg_ha" = 0; "tsp_kg_ha" = 35; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 5 },
            @{ "stage" = "top_dressing_1"; "timing_weeks" = 2; "timing_description" = "2 Weeks after establishment"; "urea_kg_ha" = 20; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "top_dressing_2"; "timing_weeks" = 4; "timing_description" = "4 Weeks after establishment"; "urea_kg_ha" = 55; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "panicle_initiation"; "timing_weeks" = 6; "timing_description" = "6 Weeks (Panicle Initiation)"; "urea_kg_ha" = 45; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "heading"; "timing_weeks" = 8; "timing_description" = "8 Weeks (Heading)"; "urea_kg_ha" = 20; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 }
        )
    },
    @{
        "zone_condition" = "wet_zone_irrigated"
        "zone_name_en" = "Wet Zone (Irrigated Paddy)"
        "zone_name_si" = "තෙත් කලාපය (වාරිජල සම්පාදනය යටතේ)"
        "zone_name_ta" = "ஈர வலயம் (நீர்ப்பாசன நிலைமைகள்)"
        "applicable_districts" = @("Kegalle", "Gampaha", "Colombo", "Galle", "Kalutara")
        "cultivar_duration" = "4_month"
        "recommended_varieties" = @("Bg 403", "Bg 406", "Bg 379/2")
        "total_requirements_kg_per_ha" = @{ "urea" = 140; "tsp" = 35; "mop" = 50; "zinc_sulphate" = 5 }
        "split_applications" = @(
            @{ "stage" = "basal"; "timing_weeks" = 0; "timing_description" = "Basic / Land Preparation"; "urea_kg_ha" = 0; "tsp_kg_ha" = 35; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 5 },
            @{ "stage" = "top_dressing_1"; "timing_weeks" = 2; "timing_description" = "2 Weeks after establishment"; "urea_kg_ha" = 20; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "top_dressing_2"; "timing_weeks" = 4; "timing_description" = "4 Weeks after establishment"; "urea_kg_ha" = 55; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "panicle_initiation"; "timing_weeks" = 7; "timing_description" = "7 Weeks (Panicle Initiation)"; "urea_kg_ha" = 45; "tsp_kg_ha" = 0; "mop_kg_ha" = 25; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "heading"; "timing_weeks" = 9; "timing_description" = "9 Weeks (Heading)"; "urea_kg_ha" = 20; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 }
        )
    },
    # Wet Zone Rainfed
    @{
        "zone_condition" = "wet_zone_rainfed"
        "zone_name_en" = "Wet Zone (Rainfed Paddy)"
        "zone_name_si" = "තෙත් කලාපය (වැසිජල සම්පාදනය යටතේ)"
        "zone_name_ta" = "ஈர வலயம் (மானாவாரி நிலைமைகள்)"
        "applicable_districts" = @("Kegalle", "Gampaha", "Colombo", "Kalutara", "Matale (Yatawaththa, Ukuwela)", "Kandy (Except Minipe, Udadumbara, etc.)", "Nuwara Eliya (Except Hanguranketha, etc.)", "Matara (Except Hakmana, etc.)", "Ratnapura (Except Embilipitiya, etc.)")
        "cultivar_duration" = "3_month"
        "recommended_varieties" = @("Bg 300", "Bw 367", "Ld 365")
        "total_requirements_kg_per_ha" = @{ "urea" = 100; "tsp" = 55; "mop" = 110; "zinc_sulphate" = 5 }
        "split_applications" = @(
            @{ "stage" = "basal"; "timing_weeks" = 0; "timing_description" = "Basic / Land Preparation"; "urea_kg_ha" = 0; "tsp_kg_ha" = 55; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 5 },
            @{ "stage" = "top_dressing_1"; "timing_weeks" = 2; "timing_description" = "2 Weeks after establishment"; "urea_kg_ha" = 25; "tsp_kg_ha" = 0; "mop_kg_ha" = 35; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "top_dressing_2"; "timing_weeks" = 4; "timing_description" = "4 Weeks after establishment"; "urea_kg_ha" = 30; "tsp_kg_ha" = 0; "mop_kg_ha" = 45; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "panicle_initiation"; "timing_weeks" = 6; "timing_description" = "6 Weeks (Panicle Initiation)"; "urea_kg_ha" = 25; "tsp_kg_ha" = 0; "mop_kg_ha" = 30; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "heading"; "timing_weeks" = 7; "timing_description" = "7 Weeks (Heading)"; "urea_kg_ha" = 20; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 }
        )
    },
    @{
        "zone_condition" = "wet_zone_rainfed"
        "zone_name_en" = "Wet Zone (Rainfed Paddy)"
        "zone_name_si" = "තෙත් කලාපය (වැසිජල සම්පාදනය යටතේ)"
        "zone_name_ta" = "ஈர வலயம் (மானாவாரி நிலைமைகள்)"
        "applicable_districts" = @("Kegalle", "Gampaha", "Colombo", "Kalutara")
        "cultivar_duration" = "3.5_month"
        "recommended_varieties" = @("Bg 352", "Bw 364", "Ld 365", "Ld 368")
        "total_requirements_kg_per_ha" = @{ "urea" = 100; "tsp" = 55; "mop" = 110; "zinc_sulphate" = 5 }
        "split_applications" = @(
            @{ "stage" = "basal"; "timing_weeks" = 0; "timing_description" = "Basic / Land Preparation"; "urea_kg_ha" = 0; "tsp_kg_ha" = 55; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 5 },
            @{ "stage" = "top_dressing_1"; "timing_weeks" = 2; "timing_description" = "2 Weeks after establishment"; "urea_kg_ha" = 25; "tsp_kg_ha" = 0; "mop_kg_ha" = 35; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "top_dressing_2"; "timing_weeks" = 4; "timing_description" = "4 Weeks after establishment"; "urea_kg_ha" = 30; "tsp_kg_ha" = 0; "mop_kg_ha" = 45; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "panicle_initiation"; "timing_weeks" = 6; "timing_description" = "6 Weeks (Panicle Initiation)"; "urea_kg_ha" = 25; "tsp_kg_ha" = 0; "mop_kg_ha" = 30; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "heading"; "timing_weeks" = 8; "timing_description" = "8 Weeks (Heading)"; "urea_kg_ha" = 20; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 }
        )
    },
    @{
        "zone_condition" = "wet_zone_rainfed"
        "zone_name_en" = "Wet Zone (Rainfed Paddy)"
        "zone_name_si" = "තෙත් කලාපය (වැසිජල සම්පාදනය යටතේ)"
        "zone_name_ta" = "ஈர வலயம் (மானாவாரி நிலைமைகள்)"
        "applicable_districts" = @("Kegalle", "Gampaha", "Colombo", "Kalutara")
        "cultivar_duration" = "4_month"
        "recommended_varieties" = @("Bg 403", "Bg 406", "Bg 379/2")
        "total_requirements_kg_per_ha" = @{ "urea" = 100; "tsp" = 55; "mop" = 110; "zinc_sulphate" = 5 }
        "split_applications" = @(
            @{ "stage" = "basal"; "timing_weeks" = 0; "timing_description" = "Basic / Land Preparation"; "urea_kg_ha" = 0; "tsp_kg_ha" = 55; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 5 },
            @{ "stage" = "top_dressing_1"; "timing_weeks" = 2; "timing_description" = "2 Weeks after establishment"; "urea_kg_ha" = 25; "tsp_kg_ha" = 0; "mop_kg_ha" = 35; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "top_dressing_2"; "timing_weeks" = 4; "timing_description" = "4 Weeks after establishment"; "urea_kg_ha" = 30; "tsp_kg_ha" = 0; "mop_kg_ha" = 45; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "panicle_initiation"; "timing_weeks" = 7; "timing_description" = "7 Weeks (Panicle Initiation)"; "urea_kg_ha" = 25; "tsp_kg_ha" = 0; "mop_kg_ha" = 30; "zinc_sulphate_kg_ha" = 0 },
            @{ "stage" = "heading"; "timing_weeks" = 9; "timing_description" = "9 Weeks (Heading)"; "urea_kg_ha" = 20; "tsp_kg_ha" = 0; "mop_kg_ha" = 0; "zinc_sulphate_kg_ha" = 0 }
        )
    }
)

$rrdiJsonStr = $rrdiSchedules | ConvertTo-Json -Depth 6
[System.IO.File]::WriteAllText((Join-Path $dataPath "agronomic_schedules\rrdi_rice_fertilizer_schedules.json"), $rrdiJsonStr, [System.Text.Encoding]::UTF8)
[System.IO.File]::WriteAllText((Join-Path $phase1Step2Path "agronomic_schedules\rrdi_rice_fertilizer_schedules.json"), $rrdiJsonStr, [System.Text.Encoding]::UTF8)
Write-Host "Exported rrdi_rice_fertilizer_schedules.json (12 complete schedules across 4 zones)."

# -------------------------------------------------------------
# 2. HORDI Vegetable & Horticultural Nutrient Matrices
# -------------------------------------------------------------
$hordiMatrices = @{
    "source" = "Department of Agriculture - Horticultural Crops Research & Development Institute (HORDI, Gannoruwa)"
    "guideline_packages" = @(
        "Fertilizer Recommendations for Hybrid Vegetables Package 1",
        "Recommendation for on-site fertilization through portable soil test kits"
    )
    "vegetable_crops" = @(
        @{
            "crop_id" = "chili"
            "name_en" = "Chili / Capsicum"
            "name_si" = "මිරිස්"
            "name_ta" = "மிளகாய்"
            "varieties" = @("MI-1", "MI-2", "KA-2", "Arunalu", "Prarthana", "Waraniya")
            "total_nutrient_target_kg_per_ha" = @{ "N" = 110; "P2O5" = 50; "K2O" = 65 }
            "commercial_fertilizers_total_kg_ha" = @{ "urea" = 230; "tsp" = 110; "mop" = 110 }
            "split_applications" = @(
                @{ "stage" = "basal"; "timing_weeks" = 0; "timing_en" = "At transplanting / basal"; "urea_kg_ha" = 65; "tsp_kg_ha" = 110; "mop_kg_ha" = 35 },
                @{ "stage" = "top_dressing_1"; "timing_weeks" = 4; "timing_en" = "4 Weeks after transplanting"; "urea_kg_ha" = 65; "tsp_kg_ha" = 0; "mop_kg_ha" = 25 },
                @{ "stage" = "top_dressing_2"; "timing_weeks" = 8; "timing_en" = "8 Weeks after transplanting"; "urea_kg_ha" = 65; "tsp_kg_ha" = 0; "mop_kg_ha" = 25 },
                @{ "stage" = "top_dressing_3"; "timing_weeks" = 12; "timing_en" = "12 Weeks after transplanting"; "urea_kg_ha" = 35; "tsp_kg_ha" = 0; "mop_kg_ha" = 25 }
            )
            "organic_matter_tons_per_ha" = 10.0
        },
        @{
            "crop_id" = "tomato"
            "name_en" = "Tomato"
            "name_si" = "තක්කාලි"
            "name_ta" = "தக்காளி"
            "varieties" = @("Thilina", "Maheshi", "Rashmi", "Roma", "Marglobe")
            "total_nutrient_target_kg_per_ha" = @{ "N" = 80; "P2O5" = 60; "K2O" = 75 }
            "commercial_fertilizers_total_kg_ha" = @{ "urea" = 175; "tsp" = 130; "mop" = 125 }
            "split_applications" = @(
                @{ "stage" = "basal"; "timing_weeks" = 0; "timing_en" = "Basal (Transplanting)"; "urea_kg_ha" = 55; "tsp_kg_ha" = 130; "mop_kg_ha" = 45 },
                @{ "stage" = "top_dressing_1"; "timing_weeks" = 3; "timing_en" = "3 Weeks after transplanting"; "urea_kg_ha" = 60; "tsp_kg_ha" = 0; "mop_kg_ha" = 40 },
                @{ "stage" = "top_dressing_2"; "timing_weeks" = 6; "timing_en" = "6 Weeks after transplanting (Flowering)"; "urea_kg_ha" = 60; "tsp_kg_ha" = 0; "mop_kg_ha" = 40 }
            )
            "organic_matter_tons_per_ha" = 10.0
        },
        @{
            "crop_id" = "big_onion"
            "name_en" = "Big Onion"
            "name_si" = "ලොකු ලූණු"
            "name_ta" = "பெரிய வெங்காயம்"
            "varieties" = @("Dambulla Red", "Poornima", "Kalpitiya Selection")
            "total_nutrient_target_kg_per_ha" = @{ "N" = 75; "P2O5" = 46; "K2O" = 50 }
            "commercial_fertilizers_total_kg_ha" = @{ "urea" = 165; "tsp" = 100; "mop" = 85 }
            "split_applications" = @(
                @{ "stage" = "basal"; "timing_weeks" = 0; "timing_en" = "Basal"; "urea_kg_ha" = 55; "tsp_kg_ha" = 100; "mop_kg_ha" = 45 },
                @{ "stage" = "top_dressing_1"; "timing_weeks" = 3; "timing_en" = "3 Weeks after transplanting"; "urea_kg_ha" = 55; "tsp_kg_ha" = 0; "mop_kg_ha" = 40 },
                @{ "stage" = "top_dressing_2"; "timing_weeks" = 6; "timing_en" = "6 Weeks after transplanting"; "urea_kg_ha" = 55; "tsp_kg_ha" = 0; "mop_kg_ha" = 0 }
            )
            "organic_matter_tons_per_ha" = 10.0
        },
        @{
            "crop_id" = "brinjal"
            "name_en" = "Brinjal (Eggplant)"
            "name_si" = "වම්බටු"
            "name_ta" = "கத்தரிக்காய்"
            "varieties" = @("Padagoda", "Thinnaveli Purple", "SM 164", "Lena Iri")
            "total_nutrient_target_kg_per_ha" = @{ "N" = 90; "P2O5" = 55; "K2O" = 60 }
            "commercial_fertilizers_total_kg_ha" = @{ "urea" = 195; "tsp" = 120; "mop" = 100 }
            "split_applications" = @(
                @{ "stage" = "basal"; "timing_weeks" = 0; "timing_en" = "Basal"; "urea_kg_ha" = 65; "tsp_kg_ha" = 120; "mop_kg_ha" = 40 },
                @{ "stage" = "top_dressing_1"; "timing_weeks" = 4; "timing_en" = "4 Weeks"; "urea_kg_ha" = 65; "tsp_kg_ha" = 0; "mop_kg_ha" = 30 },
                @{ "stage" = "top_dressing_2"; "timing_weeks" = 8; "timing_en" = "8 Weeks"; "urea_kg_ha" = 65; "tsp_kg_ha" = 0; "mop_kg_ha" = 30 }
            )
            "organic_matter_tons_per_ha" = 10.0
        },
        @{
            "crop_id" = "cabbage"
            "name_en" = "Cabbage / Cauliflower"
            "name_si" = "ගෝවා"
            "name_ta" = "கோவா"
            "varieties" = @("K-K Cross", "Green Coronet", "Summer Green")
            "total_nutrient_target_kg_per_ha" = @{ "N" = 110; "P2O5" = 65; "K2O" = 80 }
            "commercial_fertilizers_total_kg_ha" = @{ "urea" = 240; "tsp" = 140; "mop" = 135 }
            "split_applications" = @(
                @{ "stage" = "basal"; "timing_weeks" = 0; "timing_en" = "Basal"; "urea_kg_ha" = 80; "tsp_kg_ha" = 140; "mop_kg_ha" = 45 },
                @{ "stage" = "top_dressing_1"; "timing_weeks" = 3; "timing_en" = "3 Weeks"; "urea_kg_ha" = 80; "tsp_kg_ha" = 0; "mop_kg_ha" = 45 },
                @{ "stage" = "top_dressing_2"; "timing_weeks" = 6; "timing_en" = "6 Weeks"; "urea_kg_ha" = 80; "tsp_kg_ha" = 0; "mop_kg_ha" = 45 }
            )
            "organic_matter_tons_per_ha" = 15.0
        },
        @{
            "crop_id" = "cucurbits"
            "name_en" = "Cucurbits (Cucumber, Bitter Gourd, Snake Gourd)"
            "name_si" = "කැකිරි / පිපිඤ්ඤා / කරවිල"
            "name_ta" = "வெள்ளரி / பாகற்காய்"
            "varieties" = @("Thinnaveli White", "MC 43", "TA 2", "Kalpitiya Hybrid")
            "total_nutrient_target_kg_per_ha" = @{ "N" = 65; "P2O5" = 45; "K2O" = 50 }
            "commercial_fertilizers_total_kg_ha" = @{ "urea" = 140; "tsp" = 100; "mop" = 85 }
            "split_applications" = @(
                @{ "stage" = "basal"; "timing_weeks" = 0; "timing_en" = "Basal"; "urea_kg_ha" = 45; "tsp_kg_ha" = 100; "mop_kg_ha" = 35 },
                @{ "stage" = "top_dressing_1"; "timing_weeks" = 3; "timing_en" = "3 Weeks"; "urea_kg_ha" = 50; "tsp_kg_ha" = 0; "mop_kg_ha" = 25 },
                @{ "stage" = "top_dressing_2"; "timing_weeks" = 6; "timing_en" = "6 Weeks"; "urea_kg_ha" = 45; "tsp_kg_ha" = 0; "mop_kg_ha" = 25 }
            )
            "organic_matter_tons_per_ha" = 10.0
        }
    )
    "soil_test_kit_calibration_matrix" = @{
        "description" = "DOA Extension calibration factors translating telemetry probe / soil test kit ratings into baseline fertilizer adjustments"
        "phosphorus_calibration" = @(
            @{ "rating" = "Very Low"; "olsen_p_ppm_range" = "< 5"; "tsp_adjustment_pct" = 125; "recommendation_text" = "Increase basal TSP by 25%" },
            @{ "rating" = "Low"; "olsen_p_ppm_range" = "5 - 10"; "tsp_adjustment_pct" = 100; "recommendation_text" = "Apply standard recommended TSP baseline" },
            @{ "rating" = "Medium"; "olsen_p_ppm_range" = "10 - 20"; "tsp_adjustment_pct" = 75; "recommendation_text" = "Reduce basal TSP by 25%" },
            @{ "rating" = "High"; "olsen_p_ppm_range" = "> 20"; "tsp_adjustment_pct" = 0; "recommendation_text" = "Omit basal TSP; soil reserves are sufficient" }
        )
        "potassium_calibration" = @(
            @{ "rating" = "Low"; "exch_k_ppm_range" = "< 60"; "mop_adjustment_pct" = 125; "recommendation_text" = "Increase total MOP by 25%" },
            @{ "rating" = "Medium"; "exch_k_ppm_range" = "60 - 120"; "mop_adjustment_pct" = 100; "recommendation_text" = "Apply standard recommended MOP baseline" },
            @{ "rating" = "High"; "exch_k_ppm_range" = "> 120"; "mop_adjustment_pct" = 60; "recommendation_text" = "Reduce total MOP by 40%" }
        )
    }
}

$hordiJsonStr = $hordiMatrices | ConvertTo-Json -Depth 6
[System.IO.File]::WriteAllText((Join-Path $dataPath "agronomic_schedules\hordi_vegetable_nutrient_matrices.json"), $hordiJsonStr, [System.Text.Encoding]::UTF8)
[System.IO.File]::WriteAllText((Join-Path $phase1Step2Path "agronomic_schedules\hordi_vegetable_nutrient_matrices.json"), $hordiJsonStr, [System.Text.Encoding]::UTF8)
Write-Host "Exported hordi_vegetable_nutrient_matrices.json."

# -------------------------------------------------------------
# 3. Soil Critical Deficiency Limits
# -------------------------------------------------------------
$criticalLimits = @{
    "reference_standard" = "DOA Soil Fertility Mapping Project & Soil Science Society of Sri Lanka (2023)"
    "deficiency_thresholds" = @{
        "ph" = @{
            "strongly_acidic" = "< 5.0"
            "moderately_acidic" = "5.0 - 5.5"
            "optimal" = "5.5 - 6.5"
            "alkaline" = "> 7.5"
            "remediation_acidic" = "Apply Agricultural Lime or Dolomite at 500 - 1000 kg/ha (200 - 400 kg/acre) 2 weeks prior to basal fertilizer application"
        }
        "electrical_conductivity_ds_m" = @{
            "non_saline" = "< 1.0"
            "slightly_saline" = "1.0 - 2.0"
            "saline_hazard" = "> 2.0"
            "remediation_saline" = "Flush field with standing clean water, improve drainage trenches, and suppress mineral chemical fertilizer until EC drops below 1.5 dS/m"
        }
        "available_phosphorus_olsen_p_mg_kg" = @{
            "very_low" = "< 5.0"
            "low" = "5.0 - 10.0"
            "medium" = "10.0 - 20.0"
            "high" = "> 20.0"
            "critical_deficiency_limit" = 10.0
            "remediation_deficient" = "Supplement with Eppawala Rock Phosphate (ERP) or increase basal TSP by 25%"
        }
        "exchangeable_potassium_k_mg_kg" = @{
            "low" = "< 60.0"
            "medium" = "60.0 - 120.0"
            "high" = "> 120.0"
            "critical_deficiency_limit" = 60.0
            "remediation_deficient" = "Apply supplementary MOP (Muriate of Potash) in 2 split top dressings"
        }
        "available_zinc_zn_mg_kg" = @{
            "deficient" = "< 1.0"
            "adequate" = ">= 1.0"
            "critical_deficiency_limit" = 1.0
            "remediation_deficient" = "Apply 5 kg/ha Zinc Sulphate (ZnSO4 . 7H2O) basal"
        }
        "exchangeable_magnesium_mg_cmol_kg" = @{
            "deficient" = "< 0.5"
            "adequate" = ">= 0.5"
            "remediation_deficient" = "Apply Dolomite (CaCO3 . MgCO3) at 500 kg/ha"
        }
    }
}

$critJsonStr = $criticalLimits | ConvertTo-Json -Depth 6
[System.IO.File]::WriteAllText((Join-Path $dataPath "national_soil_survey\soil_critical_deficiency_limits.json"), $critJsonStr, [System.Text.Encoding]::UTF8)
[System.IO.File]::WriteAllText((Join-Path $phase1Step2Path "national_soil_survey\soil_critical_deficiency_limits.json"), $critJsonStr, [System.Text.Encoding]::UTF8)
Write-Host "Exported soil_critical_deficiency_limits.json."

# -------------------------------------------------------------
# 4. Calibrated Sri Lankan Crop Nutrient Benchmarks CSV
# -------------------------------------------------------------
$benchmarkHeader = "crop_id,crop_name,category,target_n_kg_ha,target_p_kg_ha,target_k_kg_ha,ph_min,ph_max,ec_max_ds_m,opt_temp_min_c,opt_temp_max_c,opt_humidity_pct,opt_rainfall_mm"
$benchmarkRows = @(
    $benchmarkHeader,
    "rice_irrigated_dry,Rice (Lowland Paddy - Irrigated Dry/Int),Field Crop,105,25,36,5.5,6.5,2.0,24,32,75,1200",
    "rice_rainfed_dry,Rice (Lowland Paddy - Rainfed Dry/Int),Field Crop,80,16,30,5.5,6.5,2.0,24,32,75,1000",
    "rice_irrigated_wet,Rice (Lowland Paddy - Irrigated Wet),Field Crop,65,16,30,5.0,6.5,1.8,22,30,80,1600",
    "rice_rainfed_wet,Rice (Lowland Paddy - Rainfed Wet),Field Crop,46,25,66,4.5,6.0,1.5,22,30,85,2000",
    "maize,Maize (Corn),Field Crop,120,40,40,5.8,7.0,1.7,21,30,65,750",
    "chili,Chili / Capsicum,Cash Crop,110,50,65,6.0,6.8,1.2,20,30,68,900",
    "tomato,Tomato,Vegetable,80,60,75,6.0,7.0,1.5,18,27,70,800",
    "big_onion,Big Onion,Cash Crop,75,46,50,6.5,7.5,1.5,18,30,60,650",
    "brinjal,Brinjal (Eggplant),Vegetable,90,55,60,5.8,6.8,1.5,21,30,70,850",
    "cabbage,Cabbage,Vegetable,110,65,80,6.0,7.0,1.5,15,22,75,900",
    "cucurbits,Cucurbits (Cucumber/Gourds),Vegetable,65,45,50,6.0,7.2,1.4,20,32,70,750",
    "green_gram,Green Gram (Mung Bean),Legume,30,40,30,6.0,7.5,1.5,22,35,60,600",
    "cowpea,Cowpea,Legume,30,40,30,5.5,7.0,1.5,20,35,65,650",
    "black_gram,Black Gram,Legume,30,40,30,6.0,7.5,1.5,22,35,60,600",
    "groundnut,Groundnut (Peanut),Legume,35,50,45,5.8,6.8,1.2,22,30,65,700",
    "banana,Banana,Fruit,150,60,200,6.0,7.5,1.5,20,32,75,1500",
    "papaya,Papaya,Fruit,90,50,120,6.0,7.0,1.3,22,32,70,1200",
    "mango,Mango,Fruit,80,40,100,5.5,7.5,1.5,24,35,60,1000",
    "coconut,Coconut,Perennial,60,30,120,5.5,7.5,2.5,22,32,75,1500",
    "potato,Potato,Highland Crop,120,80,120,5.0,6.2,1.2,12,20,80,1000",
    "cassava,Cassava (Manioc),Tuber,80,40,100,5.0,6.5,1.5,22,32,70,1100"
)

[System.IO.File]::WriteAllLines((Join-Path $dataPath "ml_training\srilankan_crop_nutrient_benchmarks.csv"), $benchmarkRows, [System.Text.Encoding]::UTF8)
[System.IO.File]::WriteAllLines((Join-Path $phase1Step2Path "ml_training\srilankan_crop_nutrient_benchmarks.csv"), $benchmarkRows, [System.Text.Encoding]::UTF8)
Write-Host "Exported srilankan_crop_nutrient_benchmarks.csv."

Write-Host "`nAll Step 2 datasets generated successfully."
