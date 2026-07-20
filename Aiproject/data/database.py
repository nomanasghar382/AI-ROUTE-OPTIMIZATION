# database.py

# Weighted road network representing cities and distances (in km)
road_network = {
    'Islamabad': {'Rawalpindi': 15, 'Taxila': 35, 'Murree': 60, 'Hasan Abdal': 45, 'Lahore': 380, 'Peshawar': 180, 'Chakwal': 110},
    'Rawalpindi': {'Islamabad': 15, 'Jhelum': 110, 'Gujranwala': 220, 'Kohat': 190},
    'Abbottabad': {'Haripur': 35, 'Mansehra': 25, 'Nathiagali': 35, 'Muzaffarabad': 70},
    'Haripur': {'Abbottabad': 35, 'Hasan Abdal': 40, 'Taxila': 45},
    'Hasan Abdal': {'Haripur': 40, 'Islamabad': 45, 'Attock': 50, 'Nowshera': 70, 'Swabi': 85},
    'Taxila': {'Islamabad': 35, 'Haripur': 45},
    'Mansehra': {'Abbottabad': 25, 'Balakot': 40, 'Besham': 120},
    'Balakot': {'Mansehra': 40, 'Naran': 85},
    'Naran': {'Balakot': 85, 'Kaghan': 20},
    'Kaghan': {'Naran': 20},
    'Muzaffarabad': {'Abbottabad': 70, 'Murree': 65},
    'Nathiagali': {'Abbottabad': 35, 'Murree': 40},
    'Murree': {'Islamabad': 60, 'Nathiagali': 40, 'Muzaffarabad': 65},
    'Peshawar': {'Islamabad': 180, 'Nowshera': 45, 'Charsadda': 30, 'Kohat': 60},
    'Nowshera': {'Peshawar': 45, 'Hasan Abdal': 70, 'Mardan': 25, 'Swabi': 50},
    'Mardan': {'Nowshera': 25, 'Swabi': 45},
    'Swabi': {'Nowshera': 50, 'Mardan': 45},
    'Charsadda': {'Peshawar': 30, 'Mardan': 40},
    'Kohat': {'Peshawar': 60, 'Rawalpindi': 190, 'Bannu': 130},
    'Bannu': {'Kohat': 130, 'Dera Ismail Khan': 160},
    'Dera Ismail Khan': {'Bannu': 160, 'Multan': 280, 'Bhakkar': 80},
    'Lahore': {'Islamabad': 380, 'Gujranwala': 70, 'Faisalabad': 180, 'Sahiwal': 170, 'Sialkot': 130, 'Multan': 340},
    'Gujranwala': {'Lahore': 70, 'Rawalpindi': 220, 'Gujrat': 50},
    'Gujrat': {'Gujranwala': 50, 'Jhelum': 60, 'Sialkot': 60},
    'Jhelum': {'Gujrat': 60, 'Rawalpindi': 110},
    'Sialkot': {'Gujrat': 60, 'Lahore': 130},
    'Faisalabad': {'Lahore': 180, 'Sargodha': 110, 'Multan': 250},
    'Sargodha': {'Faisalabad': 110, 'Chakwal': 140, 'Mianwali': 110},
    'Chakwal': {'Sargodha': 140, 'Islamabad': 110},
    'Multan': {'Faisalabad': 250, 'Sahiwal': 160, 'Bahawalpur': 100, 'Dera Ismail Khan': 280, 'Lahore': 340, 'Sukkur': 390},
    'Sahiwal': {'Lahore': 170, 'Multan': 160},
    'Bahawalpur': {'Multan': 100, 'Rahim Yar Khan': 200},
    'Rahim Yar Khan': {'Bahawalpur': 200, 'Sukkur': 180},
    'Sukkur': {'Rahim Yar Khan': 180, 'Hyderabad': 330, 'Quetta': 390, 'Multan': 390},
    'Hyderabad': {'Sukkur': 330, 'Karachi': 160},
    'Karachi': {'Hyderabad': 160, 'Gwadar': 630},
    'Quetta': {'Sukkur': 390, 'Sibi': 160},
    'Sibi': {'Quetta': 160, 'Sukkur': 230},
    'Attock': {'Hasan Abdal': 50},
    'Mianwali': {'Sargodha': 110, 'Bhakkar': 90},
    'Bhakkar': {'Mianwali': 90, 'Dera Ismail Khan': 80},
    'Besham': {'Mansehra': 120, 'Chilas': 200},
    'Chilas': {'Besham': 200, 'Gilgit': 130},
    'Gilgit': {'Chilas': 130, 'Hunza': 100},
    'Hunza': {'Gilgit': 100},
    'Gwadar': {'Karachi': 630}
}


def make_network_bidirectional(network):
    for city, neighbours in list(network.items()):
        for neighbour, distance in list(neighbours.items()):
            network.setdefault(neighbour, {})
            network[neighbour].setdefault(city, distance)


make_network_bidirectional(road_network)

FULL_ROAD_NETWORK = {
    city: neighbours.copy()
    for city, neighbours in road_network.items()
}

ROAD_TYPES = [
    'All Roads',
    'Motorway',
    'Highway',
    'Local Road'
]

road_details = {}


def add_road_detail(city1, city2, road_type, road_name=''):
    road_details[frozenset((city1, city2))] = {
        'type': road_type,
        'name': road_name
    }


# Motorways (simplified city-to-city model for this academic project)
# M-1 corridor
add_road_detail('Islamabad', 'Peshawar', 'Motorway', 'M-1')
add_road_detail('Hasan Abdal', 'Swabi', 'Motorway', 'M-1')
add_road_detail('Swabi', 'Nowshera', 'Motorway', 'M-1')
add_road_detail('Nowshera', 'Peshawar', 'Motorway', 'M-1')

# M-15 / Hazara Motorway corridor
add_road_detail('Hasan Abdal', 'Haripur', 'Motorway', 'M-15')
add_road_detail('Haripur', 'Abbottabad', 'Motorway', 'M-15')
add_road_detail('Abbottabad', 'Mansehra', 'Motorway', 'M-15')
add_road_detail('Haripur', 'Taxila', 'Highway', 'GT Road / Hazara Link')
add_road_detail('Islamabad', 'Taxila', 'Highway', 'GT Road')
add_road_detail('Hasan Abdal', 'Islamabad', 'Highway', 'GT Road')
add_road_detail('Islamabad', 'Rawalpindi', 'Highway', 'GT Road')

# Other motorway corridors already represented in the network
add_road_detail('Islamabad', 'Lahore', 'Motorway', 'M-2')
add_road_detail('Lahore', 'Multan', 'Motorway', 'M-3 / M-4')
add_road_detail('Multan', 'Sukkur', 'Motorway', 'M-5')
add_road_detail('Lahore', 'Sialkot', 'Motorway', 'M-11')
add_road_detail('Hyderabad', 'Karachi', 'Motorway', 'M-9')

# Highways
for city1, city2 in [
    ('Islamabad', 'Rawalpindi'), ('Rawalpindi', 'Jhelum'),
    ('Jhelum', 'Gujrat'), ('Gujrat', 'Gujranwala'),
    ('Gujranwala', 'Lahore'), ('Lahore', 'Sahiwal'),
    ('Sahiwal', 'Multan'), ('Multan', 'Bahawalpur'),
    ('Bahawalpur', 'Rahim Yar Khan'), ('Rahim Yar Khan', 'Sukkur'),
    ('Sukkur', 'Hyderabad'), ('Hyderabad', 'Karachi'),
    ('Karachi', 'Gwadar'), ('Peshawar', 'Nowshera'),
    ('Nowshera', 'Mardan'), ('Peshawar', 'Kohat'),
    ('Kohat', 'Bannu'), ('Bannu', 'Dera Ismail Khan'),
    ('Dera Ismail Khan', 'Multan'), ('Abbottabad', 'Mansehra'),
    ('Mansehra', 'Besham'), ('Besham', 'Chilas'),
    ('Chilas', 'Gilgit'), ('Gilgit', 'Hunza')
]:
    add_road_detail(city1, city2, 'Highway')


def get_road_info(city1, city2):
    return road_details.get(
        frozenset((city1, city2)),
        {'type': 'Local Road', 'name': ''}
    )


def get_road_type(city1, city2):
    return get_road_info(city1, city2)['type']


def get_road_name(city1, city2):
    return get_road_info(city1, city2)['name']


def get_filtered_network(selected_road_type):
    if selected_road_type not in ROAD_TYPES:
        selected_road_type = 'All Roads'

    filtered_network = {city: {} for city in FULL_ROAD_NETWORK}
    for city, neighbours in FULL_ROAD_NETWORK.items():
        for neighbour, distance in neighbours.items():
            current_type = get_road_type(city, neighbour)
            if selected_road_type == 'All Roads' or current_type == selected_road_type:
                filtered_network[city][neighbour] = distance
    return filtered_network


def apply_road_filter(selected_road_type):
    selected_network = get_filtered_network(selected_road_type)
    road_network.clear()
    for city, neighbours in selected_network.items():
        road_network[city] = neighbours.copy()
    return road_network


def reset_road_network():
    return apply_road_filter('All Roads')


def get_road_label(city1, city2):
    info = get_road_info(city1, city2)
    distance = FULL_ROAD_NETWORK.get(city1, {}).get(city2)
    if distance is None:
        distance = FULL_ROAD_NETWORK.get(city2, {}).get(city1, 0)
    if info['name']:
        return f"{info['name']} | {distance} km"
    return f"{info['type']} | {distance} km"


# Straight-line distance heuristics for A* (currently Islamabad-based)
heuristics = {
    'Islamabad': 0, 'Rawalpindi': 10, 'Taxila': 25, 'Hasan Abdal': 35, 'Attock': 70,
    'Haripur': 50, 'Abbottabad': 65, 'Mansehra': 85, 'Balakot': 110, 'Naran': 160, 'Kaghan': 150,
    'Nathiagali': 45, 'Murree': 40, 'Muzaffarabad': 75, 'Peshawar': 140, 'Nowshera': 100,
    'Mardan': 110, 'Swabi': 80, 'Charsadda': 130, 'Kohat': 150, 'Bannu': 230, 'Dera Ismail Khan': 300,
    'Chakwal': 90, 'Jhelum': 100, 'Gujrat': 150, 'Sialkot': 180, 'Gujranwala': 190, 'Lahore': 270,
    'Sargodha': 170, 'Faisalabad': 240, 'Mianwali': 200, 'Bhakkar': 260,
    'Sahiwal': 320, 'Multan': 400, 'Bahawalpur': 480, 'Rahim Yar Khan': 650, 'Sukkur': 800,
    'Hyderabad': 1050, 'Karachi': 1150, 'Quetta': 700, 'Sibi': 650, 'Besham': 160,
    'Chilas': 250, 'Gilgit': 320, 'Hunza': 380, 'Gwadar': 1500
}
