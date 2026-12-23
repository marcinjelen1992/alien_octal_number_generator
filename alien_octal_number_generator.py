import re
import tkinter as tk
from tkinter import filedialog, messagebox

MAX_SUPPORTED = 777777777777777


def dec_to_octal_digit_array(input_val):
    try:
        input_n = int(input_val)
    except (ValueError, TypeError):
        return None

    if abs(input_n) > MAX_SUPPORTED:
        return None

    return [int(d, 8) for d in str(abs(input_n))]


def number_to_amo_bere_combined(number):
    if not isinstance(number, int) or isinstance(number, bool):
        return "Incorrect number"

    if re.search(r"[89]", str(abs(number))):
        return "Incorrect number (not octal)"

    if abs(number) > MAX_SUPPORTED:
        return "higher numbers are not currently supported"

    units = ["", "hro", "ko", "ah", "mel", "jah", "sel", "farel"]
    higher_units = ["bro", "hro", "ko", "hah", "mel", "jah", "sel", "farel"]

    units_above_hundred = [
        "bro",
        "brohro",
        "broko",
        "brohah",
        "bromel",
        "brojah",
        "brosel",
        "brofarel",
        "error8",
        "error9",
    ]

    teens = ["soko", "oko", "karo", "rano", "naro", "telu", "alu", "halu"]

    higher_teens = [
        "brosoko",
        "brooko",
        "brokaro",
        "brorano",
        "bronaro",
        "brotelu",
        "broalu",
        "brohalu",
        "error18",
        "error19",
    ]

    di_teens = [
        "tebro",
        "tehro",
        "teko",
        "tehah",
        "temel",
        "tejah",
        "tesel",
        "tefarel",
    ]

    higher_di_teens = [
        "tehrotebro",
        "tehrotehro",
        "tehroteko",
        "tehrotehah",
        "tehrotemel",
        "tehrotejah",
        "tehrotesel",
        "tehrotefarel",
        "error28",
        "error29",
    ]

    tens = ["", "", "", "hah", "mele", "jah", "sele", "fare"]

    tens_above_hundred = [
        "",
        "",
        "",
        "tehah",
        "temele",
        "tejah",
        "tesele",
        "tefare",
        "error80",
        "error90",
    ]

    hundreds = ["", "ek", "konek", "ahtek", "melek", "jahek", "selek", "farek"]

    group_names = ["", "tu", "tam", "mis", "deris"]

    # ---------- DIGIT-BASED CORE ----------

    sign = "minus " if number < 0 else ""
    digits = dec_to_octal_digit_array(number)
    if not digits:
        return "Incorrect number"

    # Group digits by 3 from the right
    groups = []
    for i in range(len(digits), 0, -3):
        groups.insert(0, digits[max(0, i - 3) : i])

    def group_to_words_from_digits(group_digits):
        if len(group_digits) == 3:
            padded = group_digits
        elif len(group_digits) == 2:
            padded = [0, *group_digits]
        else:
            padded = [0, 0, *group_digits]

        h, t, u = padded
        words = []

        # ---------- HUNDREDS ----------
        if h:
            words.append(hundreds[h])

        # ---------- BELOW 100 ----------
        if h == 0:
            if t == 0:
                words.append(units[u])
            elif t == 1:
                words.append(teens[u])
            elif t == 2:
                words.append(di_teens[u])
            else:
                if t:
                    words.append(tens[t])
                if u:
                    words.append(higher_units[u])
                else:
                    words.append("bro")
            return " ".join(w for w in words if w)

        # ---------- 100+ GRAMMAR ----------
        if t == 0:
            words.append(units_above_hundred[u])
        elif t == 1:
            words.append(higher_teens[u])
        elif t == 2:
            words.append(higher_di_teens[u])
        else:
            if t:
                words.append(tens_above_hundred[t])
            if u:
                words.append(higher_units[u])

        return " ".join(w for w in words if w)

    result = []

    for index, group_digits in enumerate(groups):
        group_value = 0
        for d in group_digits:
            group_value = group_value * 8 + d
        if not group_value:
            continue

        group_index = len(groups) - index - 1
        group_name = group_names[group_index]

        if group_index == 0:
            spoken = group_to_words_from_digits(group_digits)
        else:
            if group_value == 1:
                spoken = group_name
            elif 2 <= group_value <= 7:
                spoken = f"{units[group_value]} {group_name}"
            elif 8 <= group_value <= 15:
                spoken = f"{teens[group_value % 8]} {group_name}"
            elif 16 <= group_value <= 23:
                spoken = f"{di_teens[group_value % 8]} {group_name}"
            else:
                spoken = f"{group_to_words_from_digits(group_digits)} {group_name}"

            # Trailing-zero -> bro
            if all(x == 0 for g in groups[index + 1 :] for x in g):
                spoken += " bro"

        result.append(spoken.strip())

    # ---------- BASE TABLES ----------

    unit_base = {
        1: "N",
        2: "NN",
        3: "NNN",
        4: "L",
        5: "LL",
        6: "LLL",
        7: "HW",
    }

    tens_prefix = {
        1: "W",
        2: "WW",
        3: "WWW",
        4: "G",
        5: "GG",
        6: "GGG",
    }

    seven_prefix = {
        1: "WW",
        2: "WWW",
        3: "G",
        4: "GG",
        5: "GGG",
    }

    tens_suffix = {
        1: "N",
        2: "NN",
        3: "NNN",
        4: "L",
        5: "LL",
        6: "LLL",
    }

    hundreds_prefix = {
        1: "Y",
        2: "YY",
        3: "YYY",
        4: "D",
        5: "DD",
        6: "DDD",
        7: "Kx",
    }

    hy_base = {
        2: "LLL",
        3: "LL",
        4: "L",
        5: "NNN",
        6: "NN",
        7: "",
    }

    hundred_suffix_for_hy = {
        0: "Y",
        1: "YY",
        2: "YYY",
        3: "D",
        4: "DD",
        5: "DDD",
        6: "Kx",
        7: "x",
    }

    # ---------- BELOW 100 ----------

    def convert_below_100(h, t, u):
        if 1 <= t <= 6 and u == 0:
            return tens_prefix[t]

        if 1 <= t <= 5 and u == 7:
            return "H" + seven_prefix[t]

        if t == 6 and u == 7:
            return "HM" + hundred_suffix_for_hy[h]

        if t == 7 and u == 0:
            return "WM" + hundred_suffix_for_hy[h]

        if t == 7 and u == 1:
            return "HWM" + hundred_suffix_for_hy[h]

        if t == 7 and 2 <= u <= 6:
            return hy_base[u] + "M" + hundred_suffix_for_hy[h]

        if t == 7 and u == 7:
            return "H" + hundred_suffix_for_hy[h]

        if t == 0:
            return unit_base.get(u, "")

        return tens_prefix[t] + tens_suffix[u]

    def convert_group(group):
        g = list(group)
        while len(g) < 3:
            g.insert(0, 0)

        h, t, u = (int(x) for x in g)

        # Special 7-bands should NOT get hundreds_prefix
        if (t == 6 and u == 7) or t == 7:
            return convert_below_100(h, t, u)

        out = ""
        if h:
            out += hundreds_prefix[h]
        out += convert_below_100(h, t, u)
        return out

    # ---------- GROUPING ----------

    oct_str = str(abs(number))
    groups_2nd = []
    for i in range(len(oct_str), 0, -3):
        groups_2nd.insert(0, digits[max(0, i - 3) : i])

    final = ""

    for i, g in enumerate(groups_2nd):
        value = int("".join(str(x) for x in g), 8)
        if not value:
            continue

        converted = convert_group(g)
        group_2nd_index = len(groups_2nd) - i - 1

        # ----- Hx replacement rules -----
        if group_2nd_index == 0:
            converted = (
                converted.replace("Kx", "KS")
                .replace("Mx", "MS")
                .replace("Hx", "HS")
            )
        elif group_2nd_index == 1:
            converted = (
                converted.replace("Kx", "KA")
                .replace("Mx", "MA")
                .replace("Hx", "HA")
            )
        elif group_2nd_index == 2:
            converted = (
                converted.replace("Kx", "KC")
                .replace("Mx", "MC")
                .replace("Hx", "HC")
            )

        # ----- group separators -----
        separator = "x"
        if group_2nd_index == 1:
            separator = "S"
        elif group_2nd_index == 2:
            separator = "A"
        elif group_2nd_index == 3:
            separator = "C"

        if group_2nd_index == 0:
            final += converted
        else:
            if value == 1:
                final += separator
            else:
                final += converted + separator

    if number == 0:
        return f"{number} = J -> ebro"
    return f"{number} = {final} -> {sign}{' '.join(result)}"


def generate_file():
    x_str = entry_x.get().strip()
    y_str = entry_y.get().strip()

    try:
        x_dec = int(x_str, 8)
        y_dec = int(y_str, 8)
    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Please enter valid octal integers (digits 0-7 only, optional leading '-').",
        )
        return

    if x_dec > y_dec:
        messagebox.showerror(
            "Invalid Range",
            "Starting octal number X must be less than or equal to Y.",
        )
        return

    save_path = filedialog.asksaveasfilename(
        title="Save Output TXT File",
        defaultextension=".txt",
        initialfile=f"{x_str}_to_{y_str}.txt",
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
    )
    if not save_path:
        return

    with open(save_path, "w", encoding="utf-8") as f:
        for dec_val in range(x_dec, y_dec + 1):
            # Format back into an octal-digit integer (matching JS input format)
            oct_str = f"-{abs(dec_val):o}" if dec_val < 0 else f"{dec_val:o}"
            oct_as_int = int(oct_str)
            f.write(number_to_amo_bere_combined(oct_as_int) + "\n")

    messagebox.showinfo(
        "Done",
        f"Generated {y_dec - x_dec + 1} lines and saved to:\n{save_path}",
    )


def main():
    global entry_x, entry_y

    root = tk.Tk()
    root.title("Octal to Alien Number Converter")
    root.resizable(False, False)

    frame = tk.Frame(root, padx=16, pady=14)
    frame.pack()

    tk.Label(frame, text="Start octal number (X):").grid(row=0, column=0, sticky="w", pady=4)
    entry_x = tk.Entry(frame, width=22)
    entry_x.grid(row=0, column=1, padx=(8, 0), pady=4)
    entry_x.insert(0, "0")

    tk.Label(frame, text="End octal number (Y):").grid(row=1, column=0, sticky="w", pady=4)
    entry_y = tk.Entry(frame, width=22)
    entry_y.grid(row=1, column=1, padx=(8, 0), pady=4)
    entry_y.insert(0, "100")

    btn = tk.Button(frame, text="Generate .txt File", command=generate_file)
    btn.grid(row=2, column=0, columnspan=2, pady=(12, 0))

    entry_x.focus()
    root.mainloop()


if __name__ == "__main__":
    main()