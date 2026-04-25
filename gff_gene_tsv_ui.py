from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox


def decode_gff_value(value: str) -> str:
    """Decode the full-width parentheses encoding exported by some GFF tools."""
    return value.replace("%FF08", "(").replace("%FF09", ")")


def parse_attributes(attribute_text: str) -> dict[str, str]:
    attributes: dict[str, str] = {}
    for part in attribute_text.split(";"):
        if not part or "=" not in part:
            continue
        key, value = part.split("=", 1)
        attributes[key] = decode_gff_value(value)
    return attributes


def convert_gff(gff_path: Path, cluster_path: Path, id_gene_path: Path) -> int:
    rows: list[tuple[str, str, str, str, str]] = []

    with gff_path.open("r", encoding="utf-8-sig") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.rstrip("\n\r")
            if not line or line.startswith("#"):
                continue

            fields = line.split("\t")
            if len(fields) < 9:
                continue
            if fields[2] != "gene":
                continue

            attributes = parse_attributes(fields[8])
            gene_name = attributes.get("Name")
            if not gene_name:
                raise ValueError(f"Line {line_number}: gene record has no Name= attribute.")

            rows.append((gene_name, fields[0], fields[3], fields[4], fields[6]))

    if not rows:
        raise ValueError("No records were found where column 3 is gene.")

    cluster_path.parent.mkdir(parents=True, exist_ok=True)
    id_gene_path.parent.mkdir(parents=True, exist_ok=True)

    with cluster_path.open("w", encoding="utf-8", newline="") as file:
        file.write("ID\tsource\tstart\tend\tstrand\n")
        for gene_name, source, start, end, strand in rows:
            file.write(f"{gene_name}\t{source}\t{start}\t{end}\t{strand}\n")

    with id_gene_path.open("w", encoding="utf-8", newline="") as file:
        file.write("ID\tgene\n")
        for gene_name, *_ in rows:
            file.write(f"{gene_name}\t{gene_name}\n")

    return len(rows)


class GffConverterApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("GFF Gene TSV Converter")
        self.geometry("720x330")
        self.minsize(680, 320)

        self.gff_path_var = tk.StringVar()
        self.output_dir_var = tk.StringVar()
        self.cluster_name_var = tk.StringVar()
        self.id_gene_name_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Select a GFF file.")

        self._build_ui()

    def _build_ui(self) -> None:
        self.columnconfigure(1, weight=1)

        tk.Label(self, text="GFF file").grid(row=0, column=0, padx=12, pady=(18, 8), sticky="w")
        tk.Entry(self, textvariable=self.gff_path_var).grid(row=0, column=1, padx=8, pady=(18, 8), sticky="ew")
        tk.Button(self, text="Browse", command=self.choose_gff).grid(row=0, column=2, padx=12, pady=(18, 8))

        tk.Label(self, text="Output folder").grid(row=1, column=0, padx=12, pady=8, sticky="w")
        tk.Entry(self, textvariable=self.output_dir_var).grid(row=1, column=1, padx=8, pady=8, sticky="ew")
        tk.Button(self, text="Browse", command=self.choose_output_dir).grid(row=1, column=2, padx=12, pady=8)

        tk.Label(self, text="Gene cluster TSV name").grid(row=2, column=0, padx=12, pady=8, sticky="w")
        tk.Entry(self, textvariable=self.cluster_name_var).grid(row=2, column=1, padx=8, pady=8, sticky="ew")

        tk.Label(self, text="ID gene TSV name").grid(row=3, column=0, padx=12, pady=8, sticky="w")
        tk.Entry(self, textvariable=self.id_gene_name_var).grid(row=3, column=1, padx=8, pady=8, sticky="ew")

        options_frame = tk.LabelFrame(self, text="Conversion rules")
        options_frame.grid(row=4, column=0, columnspan=3, padx=12, pady=12, sticky="ew")
        options_frame.columnconfigure(0, weight=1)
        rule_text = (
            "Only rows where column 3 is gene are exported. ID uses the Name= attribute. "
            "source/start/end/strand use columns 1/4/5/7. The second TSV repeats Name= "
            "in both ID and gene columns."
        )
        tk.Label(options_frame, text=rule_text, anchor="w", justify="left", wraplength=660).grid(
            row=0, column=0, padx=10, pady=8, sticky="ew"
        )

        action_frame = tk.Frame(self)
        action_frame.grid(row=5, column=0, columnspan=3, padx=12, pady=8, sticky="ew")
        action_frame.columnconfigure(0, weight=1)
        tk.Label(action_frame, textvariable=self.status_var, anchor="w").grid(row=0, column=0, sticky="ew")
        tk.Button(action_frame, text="Convert", command=self.run_convert, width=14).grid(row=0, column=1, padx=(12, 0))

    def choose_gff(self) -> None:
        filename = filedialog.askopenfilename(
            title="Select GFF file",
            filetypes=[("GFF files", "*.gff *.gff3"), ("All files", "*.*")],
        )
        if not filename:
            return

        gff_path = Path(filename)
        self.gff_path_var.set(str(gff_path))
        if not self.output_dir_var.get():
            self.output_dir_var.set(str(gff_path.parent))
        self.cluster_name_var.set(f"{gff_path.stem}_gene_cluster.tsv")
        self.id_gene_name_var.set(f"{gff_path.stem}_ID_gene.tsv")
        self.status_var.set("GFF file selected. Ready to convert.")

    def choose_output_dir(self) -> None:
        dirname = filedialog.askdirectory(title="Select output folder")
        if dirname:
            self.output_dir_var.set(dirname)

    def run_convert(self) -> None:
        try:
            gff_path = Path(self.gff_path_var.get().strip())
            output_dir = Path(self.output_dir_var.get().strip())
            cluster_name = self.cluster_name_var.get().strip()
            id_gene_name = self.id_gene_name_var.get().strip()

            if not gff_path.is_file():
                raise ValueError("Please select a valid GFF file.")
            if not output_dir:
                raise ValueError("Please select an output folder.")
            if not cluster_name or not id_gene_name:
                raise ValueError("Please enter both output file names.")
            if Path(cluster_name).suffix.lower() != ".tsv" or Path(id_gene_name).suffix.lower() != ".tsv":
                raise ValueError("Output file names must end with .tsv.")

            cluster_path = output_dir / cluster_name
            id_gene_path = output_dir / id_gene_name
            row_count = convert_gff(gff_path, cluster_path, id_gene_path)

            self.status_var.set(f"Done: exported {row_count} gene records.")
            messagebox.showinfo(
                "Done",
                f"Exported {row_count} gene records.\n\nGene cluster TSV:\n{cluster_path}\n\nID gene TSV:\n{id_gene_path}",
            )
        except Exception as exc:
            self.status_var.set("Conversion failed.")
            messagebox.showerror("Conversion failed", str(exc))


if __name__ == "__main__":
    app = GffConverterApp()
    app.mainloop()
