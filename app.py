import copy
import json
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


class JsonExporterApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("GeoJSON Export Tool")
        self.root.geometry("900x600")
        try:
            # Otvori prozor maksimalno (Windows)
            self.root.state("zoomed")
        except Exception:
            # Ako 'zoomed' nije podržan, ostavi default veličinu
            pass
        try:
            # Ikona aplikacije (mora postojati icon.ico u istom folderu)
            self.root.iconbitmap("icon.ico")
        except Exception:
            # Ako ikona nedostaje ili format nije podržan, samo preskoči bez rušenja aplikacije
            pass

        self.template_path_var = tk.StringVar()
        self.input_dir_var = tk.StringVar()
        self.output_dir_var = tk.StringVar()
        self.input_ext_var = tk.StringVar(value=".geojson")
        self.output_ext_var = tk.StringVar(value=".txt")
        self.filename_pattern_var = tk.StringVar(
            value="{SGP}_{GJ_Naziv}_{IndexOdsje}.txt"
        )
        self.include_properties_var = tk.BooleanVar(value=False)
        self.custom_key_var = tk.StringVar()
        self.custom_value_var = tk.StringVar()
        self.selected_insert_path = ()
        self.selected_insert_label = tk.StringVar(value="Odabrana lokacija: ROOT")

        self.template_data = None
        self.json_tree = None
        self.node_paths = {}
        self.node_states = {}
        self.node_labels = {}
        self.custom_insertions = []

        self._build_ui()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=12)
        main.pack(fill=tk.BOTH, expand=True)

        # Template selection
        template_frame = ttk.LabelFrame(main, text="1. Učitaj JSON šablon")
        template_frame.pack(fill=tk.X, pady=6)
        self._add_file_selector(
            template_frame,
            label="Template datoteka:",
            variable=self.template_path_var,
            command=self._load_template_file,
            filetypes=[("GeoJSON", "*.geojson"), ("JSON", "*.json"), ("Svi fajlovi", "*.*")],
        )

        # Directory selectors
        dir_frame = ttk.LabelFrame(main, text="2. Direktoriji")
        dir_frame.pack(fill=tk.X, pady=6)
        self._add_directory_selector(
            dir_frame,
            label="Ulazni direktorij:",
            variable=self.input_dir_var,
            command=self._browse_input_dir,
        )
        self._add_directory_selector(
            dir_frame,
            label="Izlazni direktorij:",
            variable=self.output_dir_var,
            command=self._browse_output_dir,
        )

        # Extensions
        ext_frame = ttk.LabelFrame(main, text="3. Ekstenzije")
        ext_frame.pack(fill=tk.X, pady=6)
        ttk.Label(ext_frame, text="Ulazna ekstenzija:").grid(row=0, column=0, sticky=tk.W, padx=4, pady=4)
        ttk.Entry(ext_frame, textvariable=self.input_ext_var, width=12).grid(row=0, column=1, padx=4, pady=4, sticky=tk.W)
        ttk.Label(ext_frame, text="Izlazna ekstenzija:").grid(row=0, column=2, sticky=tk.W, padx=4, pady=4)
        ttk.Entry(ext_frame, textvariable=self.output_ext_var, width=12).grid(row=0, column=3, padx=4, pady=4, sticky=tk.W)

        # Properties selection
        props_frame = ttk.LabelFrame(main, text="4. Parametri za export")
        props_frame.pack(fill=tk.BOTH, expand=True, pady=6)
        ttk.Label(
            props_frame,
            text="Potpuno stablo JSON-a (čekirano = uključeno u export). Klik na stavku mijenja stanje cijele grane.",
        ).pack(anchor=tk.W, padx=4, pady=4)

        tree_container = ttk.Frame(props_frame)
        tree_container.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        self.json_tree = ttk.Treeview(tree_container, show="tree")
        self.json_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.json_tree.yview)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.json_tree.configure(yscrollcommand=tree_scroll.set)
        self.json_tree.bind("<Button-1>", self._on_tree_item_click)
        self.json_tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        ttk.Checkbutton(
            props_frame,
            text="Zadrži properties u izlazu (ako je grana uključena)",
            variable=self.include_properties_var,
        ).pack(anchor=tk.W, padx=4, pady=2)

        insert_frame = ttk.LabelFrame(props_frame, text="Dodaj ključ/vrijednost na odabranu lokaciju")
        insert_frame.pack(fill=tk.X, padx=4, pady=6)
        ttk.Label(insert_frame, textvariable=self.selected_insert_label, foreground="gray").grid(
            row=0, column=0, columnspan=3, sticky=tk.W, padx=4, pady=(0, 2)
        )
        ttk.Label(insert_frame, text="Key:").grid(row=1, column=0, padx=4, pady=4, sticky=tk.W)
        ttk.Entry(insert_frame, textvariable=self.custom_key_var).grid(row=1, column=1, padx=4, pady=4, sticky=tk.EW)
        ttk.Label(insert_frame, text="Value (JSON ili tekst):").grid(row=2, column=0, padx=4, pady=4, sticky=tk.W)
        ttk.Entry(insert_frame, textvariable=self.custom_value_var).grid(row=2, column=1, padx=4, pady=4, sticky=tk.EW)
        insert_frame.columnconfigure(1, weight=1)
        ttk.Button(insert_frame, text="Dodaj", command=self._add_custom_property).grid(row=1, column=2, rowspan=2, padx=4, pady=4)

        # Filename pattern
        pattern_frame = ttk.LabelFrame(main, text="5. Naziv izlazne datoteke")
        pattern_frame.pack(fill=tk.X, pady=6)
        ttk.Label(
            pattern_frame,
            text="Šablon naziva (koristi {NazivParametra} za dinamičke vrijednosti):",
        ).pack(anchor=tk.W, padx=4, pady=4)
        ttk.Entry(pattern_frame, textvariable=self.filename_pattern_var).pack(fill=tk.X, padx=4, pady=4)

        # Export button
        ttk.Button(main, text="Exportuj", command=self._export_files).pack(pady=10)

        # Log output
        log_frame = ttk.LabelFrame(main, text="Log")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=6)
        self.log_text = tk.Text(log_frame, height=10, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

    def _add_file_selector(self, parent, label, variable, command, filetypes):
        row = ttk.Frame(parent)
        row.pack(fill=tk.X, padx=4, pady=4)

        ttk.Label(row, text=label, width=18).pack(side=tk.LEFT)
        ttk.Entry(row, textvariable=variable).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)
        ttk.Button(row, text="Odaberi", command=lambda: command(filetypes)).pack(side=tk.LEFT)

    def _add_directory_selector(self, parent, label, variable, command):
        row = ttk.Frame(parent)
        row.pack(fill=tk.X, padx=4, pady=4)

        ttk.Label(row, text=label, width=18).pack(side=tk.LEFT)
        ttk.Entry(row, textvariable=variable).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)
        ttk.Button(row, text="Odaberi", command=command).pack(side=tk.LEFT)

    def _load_template_file(self, filetypes):
        path = filedialog.askopenfilename(filetypes=filetypes)
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.template_data = data
            self.node_states = {}
            self.custom_insertions = []
            self.selected_insert_path = ()
            self.selected_insert_label.set("Odabrana lokacija: ROOT")
            self._build_json_tree()
            self.template_path_var.set(path)
            self._log(f"Učitan šablon: {path}")
        except Exception as exc:
            messagebox.showerror("Greška", f"Ne mogu učitati šablon:\n{exc}")

    def _browse_input_dir(self):
        directory = filedialog.askdirectory()
        if directory:
            self.input_dir_var.set(directory)

    def _browse_output_dir(self):
        directory = filedialog.askdirectory()
        if directory:
            self.output_dir_var.set(directory)

    def _export_files(self):
        template_path = self.template_path_var.get()
        input_dir = self.input_dir_var.get()
        output_dir = self.output_dir_var.get()
        input_ext = self._normalize_extension(self.input_ext_var.get())
        output_ext = self._normalize_extension(self.output_ext_var.get())
        pattern = self.filename_pattern_var.get().strip()

        if not template_path:
            messagebox.showwarning("Upozorenje", "Prvo učitaj šablon.")
            return
        if not input_dir or not Path(input_dir).is_dir():
            messagebox.showwarning("Upozorenje", "Odaberi validan ulazni direktorij.")
            return
        if not output_dir or not Path(output_dir).is_dir():
            messagebox.showwarning("Upozorenje", "Odaberi validan izlazni direktorij.")
            return
        if not pattern:
            messagebox.showwarning("Upozorenje", "Definiši šablon za naziv izlaza.")
            return

        files = sorted(Path(input_dir).glob(f"*{input_ext}"))
        if not files:
            messagebox.showinfo("Info", f"Nema fajlova sa ekstenzijom {input_ext}.")
            return

        exported = 0
        for file_path in files:
            try:
                data = self._load_geojson(file_path)
                data = self._normalize_geojson(data)
                data = self._apply_custom_insertions(data)
                filtered_data = self._apply_selection_to_data(data)
                format_props = self._collect_filename_properties(data)
                filename = self._build_filename(pattern, format_props, file_path.stem, output_ext)
                out_path = Path(output_dir) / filename
                self._write_output(out_path, filtered_data)
                exported += 1
                self._log(f"Exportovan: {file_path.name} -> {out_path.name}")
            except Exception as exc:
                self._log(f"Greška ({file_path.name}): {exc}")

        messagebox.showinfo("Gotovo", f"Završen export. Obradjeno fajlova: {exported}")

    def _normalize_extension(self, value: str) -> str:
        value = value.strip()
        if not value:
            return ""
        if not value.startswith("."):
            value = "." + value
        return value

    def _load_geojson(self, path: Path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _build_json_tree(self):
        if self.json_tree is None or self.template_data is None:
            return
        self.json_tree.delete(*self.json_tree.get_children())
        self.node_labels = {}
        self.node_paths = {}
        root_state = self.node_states.get((), True)
        root_id = self.json_tree.insert(
            "",
            tk.END,
            text=self._format_node_text("ROOT", self.template_data, root_state),
            open=True,
        )
        self.node_paths[root_id] = ()
        self.node_labels[()] = "ROOT"
        if () not in self.node_states:
            self.node_states[()] = True
        self._add_tree_children(root_id, self.template_data, ())
        self.json_tree.focus(root_id)
        self.json_tree.selection_set(root_id)
        self.selected_insert_path = ()
        self.selected_insert_label.set("Odabrana lokacija: ROOT")

    def _add_tree_children(self, parent_id, value, path):
        if isinstance(value, dict):
            for key, child in value.items():
                child_path = path + (key,)
                node_id = self._insert_tree_item(parent_id, key, child_path, child)
                self._add_tree_children(node_id, child, child_path)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                label = f"[{index}]"
                child_path = path + (index,)
                node_id = self._insert_tree_item(parent_id, label, child_path, child)
                self._add_tree_children(node_id, child, child_path)

    def _insert_tree_item(self, parent_id, label, path, value):
        state = self.node_states.get(path, True)
        str_label = str(label)
        item_id = self.json_tree.insert(parent_id, tk.END, text=self._format_node_text(str_label, value, state), open=False)
        self.node_paths[item_id] = path
        self.node_labels[path] = str_label
        if path not in self.node_states:
            self.node_states[path] = True
        return item_id

    def _format_node_text(self, label, value, checked):
        mark = "[x]" if checked else "[ ]"
        preview = ""
        if isinstance(value, dict):
            preview = "{...}"
        elif isinstance(value, list):
            preview = f"[... len={len(value)}]"
        else:
            preview = f"= {value!r}"
        return f"{mark} {label} {preview}"

    def _on_tree_item_click(self, event):
        item_id = self.json_tree.identify_row(event.y)
        column = self.json_tree.identify_column(event.x)
        if not item_id or column != "#0":
            return
        bbox = self.json_tree.bbox(item_id, column)
        if not bbox:
            return
        x, _, _, _ = bbox
        if event.x <= x + 20:
            self.json_tree.focus(item_id)
            self.json_tree.selection_set(item_id)
            self._toggle_tree_item(item_id)
            return "break"
        return

    def _toggle_tree_item(self, item_id):
        path = self.node_paths.get(item_id)
        if path is None:
            return
        current = self.node_states.get(path, True)
        new_state = not current
        self._set_tree_state_recursive(item_id, new_state)

    def _set_tree_state_recursive(self, item_id, state):
        path = self.node_paths.get(item_id)
        if path is None:
            return
        self.node_states[path] = state
        value = self._get_value_by_path(self.template_data, path) if self.template_data is not None else None
        label = self.node_labels.get(path, "")
        self.json_tree.item(item_id, text=self._format_node_text(label, value, state))
        for child_id in self.json_tree.get_children(item_id):
            self._set_tree_state_recursive(child_id, state)

    def _on_tree_select(self, _event):
        selection = self.json_tree.selection()
        if not selection:
            return
        item_id = selection[0]
        path = self.node_paths.get(item_id, ())
        target_path = path
        value = self._get_value_by_path(self.template_data, target_path)
        if not isinstance(value, dict):
            ancestor_path = target_path
            while ancestor_path:
                ancestor_path = ancestor_path[:-1]
                ancestor_value = self._get_value_by_path(self.template_data, ancestor_path)
                if isinstance(ancestor_value, dict):
                    target_path = ancestor_path
                    break
            else:
                target_path = ()
        self.selected_insert_path = target_path
        self.selected_insert_label.set(f"Odabrana lokacija: {self._format_path_for_display(target_path)}")

    def _get_value_by_path(self, data, path):
        current = data
        for key in path:
            if isinstance(key, int):
                if not isinstance(current, list) or key >= len(current):
                    return None
                current = current[key]
            else:
                if not isinstance(current, dict):
                    return None
                current = current.get(key)
        return current

    def _add_custom_property(self):
        if self.template_data is None:
            messagebox.showwarning("Upozorenje", "Prvo učitaj šablon.")
            return
        path = self.selected_insert_path or ()
        target = self._get_value_by_path(self.template_data, path)
        if not isinstance(target, dict):
            messagebox.showwarning("Upozorenje", "Odabrana stavka nije dict. Odaberi ključ gdje je moguće dodati par.")
            return
        key = self.custom_key_var.get().strip()
        if not key:
            messagebox.showwarning("Upozorenje", "Unesi naziv ključa.")
            return
        raw_value = self.custom_value_var.get().strip()
        if not raw_value:
            messagebox.showwarning("Upozorenje", "Unesi vrijednost (JSON ili tekst).")
            return
        value = self._parse_custom_value(raw_value)
        target[key] = value
        self.custom_insertions.append((path, key, value))
        self.node_states[path + (key,)] = True
        self._build_json_tree()
        self.selected_insert_path = path
        self.selected_insert_label.set(f"Odabrana lokacija: {self._format_path_for_display(path)}")
        self.custom_key_var.set("")
        self.custom_value_var.set("")
        self._log(f"Dodat ključ '{key}' na putanji {path or 'ROOT'}.")

    def _parse_custom_value(self, raw_value: str):
        try:
            return json.loads(raw_value)
        except json.JSONDecodeError:
            return raw_value

    def _apply_custom_insertions(self, data):
        for parent_path, key, value in self.custom_insertions:
            target = self._get_value_by_path(data, parent_path)
            if not isinstance(target, dict):
                self._log(f"Upozorenje: ne mogu dodati '{key}' na {parent_path}, nije dict u ovoj datoteci.")
                continue
            target[key] = copy.deepcopy(value)
        return data

    def _format_path_for_display(self, path):
        if not path:
            return "ROOT"
        parts = []
        for key in path:
            if isinstance(key, int):
                parts.append(f"[{key}]")
            else:
                parts.append(str(key))
        return " > ".join(parts)

    def _apply_selection_to_data(self, data):
        if self.template_data is None:
            return data
        filtered, included = self._filter_by_path(data, ())
        if not included:
            raise ValueError("Nijedna stavka nije odabrana za export.")
        if not self.include_properties_var.get():
            self._strip_properties(filtered)
        return filtered

    def _filter_by_path(self, value, path):
        state = self.node_states.get(path, True)
        if not state:
            return None, False
        if isinstance(value, dict):
            new_dict = {}
            for key, child in value.items():
                child_val, included = self._filter_by_path(child, path + (key,))
                if included:
                    new_dict[key] = child_val
            return new_dict, True
        if isinstance(value, list):
            new_list = []
            for idx, child in enumerate(value):
                child_val, included = self._filter_by_path(child, path + (idx,))
                if included:
                    new_list.append(child_val)
            return new_list, True
        return value, True

    def _strip_properties(self, data):
        if not isinstance(data, dict):
            return
        features = data.get("features")
        if not isinstance(features, list):
            return
        for feature in features:
            if isinstance(feature, dict) and "properties" in feature:
                feature.pop("properties", None)

    def _collect_filename_properties(self, data):
        features = data.get("features")
        if isinstance(features, list) and features:
            props = features[0].get("properties")
            if isinstance(props, dict):
                return props
        return {}

    def _normalize_geometry(self, geometry):
        if not geometry:
            return None
        geom_type = geometry.get("type")
        coordinates = geometry.get("coordinates")
        if geom_type == "MultiPolygon" and coordinates:
            polygon_coords = coordinates[0]
            return {"coordinates": polygon_coords, "type": "Polygon"}
        return geometry

    def _normalize_geojson(self, data):
        features = data.get("features")
        if not isinstance(features, list):
            return data
        for feature in features:
            if isinstance(feature, dict):
                geometry = feature.get("geometry")
                if geometry:
                    feature["geometry"] = self._normalize_geometry(geometry)
        return data

    def _build_filename(self, pattern, properties, default_stem, output_ext):
        try:
            filename = pattern.format(**properties)
        except KeyError as missing:
            raise ValueError(f"Nedostaje vrijednost za {missing} u šablonu naziva.")

        filename = filename.strip()
        filename = filename.replace("/", "_").replace("\\", "_")
        if not filename:
            filename = default_stem
        if not filename.endswith(output_ext):
            filename += output_ext
        return filename

    def _write_output(self, path: Path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _log(self, message: str):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    JsonExporterApp().run()

