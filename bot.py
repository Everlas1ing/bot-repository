import json
import os
from datetime import datetime

DATA_FILE = "finance_data.json"

def load_data():
    """Зчитує дані з файлу JSON. Якщо файлу немає, створює базову структуру."""
    if not os.path.exists(DATA_FILE):
        return {"budget": 0.0, "expenses": []}
    
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        try:
            return json.load(file)
        except json.JSONDecodeError:
            return {"budget": 0.0, "expenses": []}

def save_data(data):
    """Зберігає поточні дані у файл JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

def show_help():
    """Виводить список доступних команд."""
    print("\n--- Доступні команди ---")
    print("допомога - показати це меню")
    print("встановити бюджет - задати загальну суму бюджету")
    print("додати витрату - записати нову витрату")
    print("показати витрати - вивести список усіх витрат")
    print("фільтр - пошук витрат за датою або категорією")
    print("залишок - перевірити залишок бюджету")
    print("звіт - підрахунок витрат по категоріях")
    print("вийти - завершити роботу")
    print("------------------------")

def set_budget(data):
    """Встановлює суму бюджету."""
    try:
        amount = float(input("Введіть суму бюджету: "))
        if amount < 0:
            print("Бюджет не може бути від'ємним.")
            return
        data["budget"] = amount
        save_data(data)
        print(f"Бюджет успішно встановлено: {amount} грн.")
    except ValueError:
        print("Помилка: введіть числове значення.")

def add_expense(data):
    """Додає нову витрату, перевіряє залишок бюджету."""
    try:
        amount = float(input("Введіть суму витрати: "))
        if amount <= 0:
            print("Сума має бути більшою за нуль.")
            return
        
        category = input("Введіть категорію (наприклад, Їжа, Транспорт, Розваги): ").strip()
        date_str = input("Введіть дату (у форматі YYYY-MM-DD): ").strip()
        
        # Перевірка правильності формату дати
        datetime.strptime(date_str, "%Y-%m-%d")
        
        comment = input("Введіть короткий коментар (необов'язково): ").strip()

        expense = {
            "amount": amount,
            "category": category,
            "date": date_str,
            "comment": comment
        }
        
        data["expenses"].append(expense)
        save_data(data)
        print("Витрату успішно додано!")

        # Перевірка бюджету
        total_expenses = sum(item["amount"] for item in data["expenses"])
        if total_expenses > data["budget"]:
            print(f"⚠️ УВАГА: Ви перевищили встановлений бюджет! Ваш баланс: {data['budget'] - total_expenses} грн.")

    except ValueError as e:
        if "time data" in str(e):
            print("Помилка: неправильний формат дати. Використовуйте YYYY-MM-DD.")
        else:
            print("Помилка: введіть правильну числову суму.")

def show_expenses(data, expense_list=None):
    """Виводить список витрат. Може приймати відфільтрований список."""
    target_list = expense_list if expense_list is not None else data["expenses"]
    
    if not target_list:
        print("Список витрат порожній.")
        return

    print("\n--- Ваші витрати ---")
    for idx, exp in enumerate(target_list, 1):
        comment_text = f" ({exp['comment']})" if exp['comment'] else ""
        print(f"{idx}. {exp['date']} | {exp['category']} | {exp['amount']} грн.{comment_text}")
    print("--------------------")

def filter_expenses(data):
    """Фільтрує витрати за різними параметрами."""
    print("Оберіть тип фільтра: 1 - за датою, 2 - за періодом, 3 - за категорією")
    choice = input("Ваш вибір (1/2/3): ").strip()

    if choice == '1':
        date_str = input("Введіть дату (YYYY-MM-DD): ").strip()
        filtered = [e for e in data["expenses"] if e["date"] == date_str]
        show_expenses(data, filtered)
        
    elif choice == '2':
        start_date = input("Введіть початкову дату (YYYY-MM-DD): ").strip()
        end_date = input("Введіть кінцеву дату (YYYY-MM-DD): ").strip()
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
            filtered = [
                e for e in data["expenses"] 
                if start <= datetime.strptime(e["date"], "%Y-%m-%d") <= end
            ]
            show_expenses(data, filtered)
        except ValueError:
            print("Помилка: неправильний формат дат.")
            
    elif choice == '3':
        category = input("Введіть категорію: ").strip().lower()
        filtered = [e for e in data["expenses"] if e["category"].lower() == category]
        show_expenses(data, filtered)
    else:
        print("Невідомий вибір.")

def show_balance(data):
    """Обчислює та виводить залишок бюджету."""
    total_expenses = sum(item["amount"] for item in data["expenses"])
    balance = data["budget"] - total_expenses
    print(f"\nЗагальний бюджет: {data['budget']} грн.")
    print(f"Загальні витрати: {total_expenses} грн.")
    print(f"Залишок коштів: {balance} грн.\n")

def category_report(data):
    """Підраховує витрати по кожній категорії."""
    if not data["expenses"]:
        print("Немає витрат для формування звіту.")
        return

    report = {}
    for exp in data["expenses"]:
        cat = exp["category"]
        report[cat] = report.get(cat, 0) + exp["amount"]

    print("\n--- Звіт за категоріями ---")
    for cat, total in report.items():
        print(f"{cat}: {total} грн.")
    print("---------------------------\n")

def main():
    """Головна функція, що відповідає за цикл спілкування з користувачем."""
    data = load_data()
    print("Привіт! Я твій Фінансовий трекер. Допоможу контролювати витрати!")
    
    while True:
        command = input("\nВведіть команду (або 'допомога' для списку): ").strip().lower()

        if command == "вийти":
            print("До зустрічі! Завершую роботу програми.")
            break
        elif command == "допомога":
            show_help()
        elif command == "встановити бюджет":
            set_budget(data)
        elif command == "додати витрату":
            add_expense(data)
        elif command == "показати витрати":
            show_expenses(data)
        elif command == "фільтр":
            filter_expenses(data)
        elif command == "залишок":
            show_balance(data)
        elif command == "звіт":
            category_report(data)
        else:
            print("Невідома команда. Введіть 'допомога' для списку команд.")

if __name__ == "__main__":
    main()
