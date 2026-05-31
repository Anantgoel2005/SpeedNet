def calculate_safe_speed(rain, visibility, traffic, wind_speed, is_night):
    """
    Inputs:
    - rain: 0 (Wet) to 1024 (Dry)
    - visibility: Meters
    - traffic: Vehicles/min
    - wind_speed: km/h (New)
    - is_night: Boolean (New)
    """
    
    # 1. Base Speed: Lower at night
    base_speed = 80 if is_night else 100

    # 2. Wind Penalty
    if wind_speed > 60: base_speed -= 30     # Gale force
    elif wind_speed > 30: base_speed -= 10   # Strong breeze

    # 3. Rain Penalty
    if rain < 300: base_speed -= 30          # Heavy Rain
    elif rain < 700: base_speed -= 10        # Light Rain
        
    # 4. Visibility Penalty
    if visibility < 50: base_speed -= 40     # Fog
    elif visibility < 200: base_speed -= 20  # Mist
        
    # 5. Traffic Caps (Overrides everything)
    if traffic > 50: return 40
    elif traffic > 30: base_speed = min(base_speed, 60)

    # 6. Safety Floor
    return max(base_speed, 20)