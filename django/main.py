import requests

# Базовый URL для API
base_url = "https://pokeapi.co/api/v2"

# 1. Отправляем GET-запрос на endpoint /pokemon для получения списка покемонов
# limit=20 означает, что мы хотим получить первых 20 покемонов
print("Получаем список первых 20 покемонов...")
response_list = requests.get(f"{base_url}/pokemon?limit=20")

if response_list.status_code == 200:
    data_list = response_list.json()

    # 2. Извлекаем имена покемонов и выводим их списком
    pokemon_names = [pokemon['name'] for pokemon in data_list['results']]
    print("Список доступных покемонов:")
    for name in pokemon_names:
        print(f"- {name}")

    # 3. Вводим с помощью input() название одного из покемонов
    # Переводим введенный текст в нижний регистр, чтобы избежать ошибок
    user_input = input("\nИмя покемона: ").lower().strip()

    # 4. Отправляем GET-запрос для получения полной информации о выбранном покемоне
    response_details = requests.get(f"{base_url}/pokemon/{user_input}")

    if response_details.status_code == 200:
        pokemon_data = response_details.json()

        # 5. Извлекаем и выводим данные о покемоне
        name = pokemon_data['name'].capitalize()

        # Извлечение типов (может быть несколько, объединяем их в строку)
        types = [t['type']['name'] for t in pokemon_data['types']]
        types_str = ", ".join(types).capitalize()

        # Вес и рост в API указываются в дециметрах и гектограммах
        weight = pokemon_data['weight'] / 10  # Переводим в кг
        height = pokemon_data['height'] / 10  # Переводим в метры

        # Извлечение способностей (abilities)
        abilities = [a['ability']['name'] for a in pokemon_data['abilities']]
        abilities_str = ", ".join(abilities).capitalize()

        print("\n--- Информация о покемоне ---")
        print(f"Имя: {name}")
        print(f"Тип: {types_str}")
        print(f"Вес: {weight} кг")
        print(f"Рост: {height} м")
        print(f"Способности: {abilities_str}")
    else:
        print(f"Ошибка: Покемон с именем '{user_input}' не найден. Проверьте правильность написания.")

else:
    print("Не удалось получить список покемонов. Проверьте подключение к интернету.")