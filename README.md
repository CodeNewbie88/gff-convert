# gff-convert

一个带图形界面的 GFF 转 TSV 小工具，用于将 Geneious 软件导出的 GFF 文件转换为 Chiplot 基因簇绘制工具可读取的表格格式。

## 功能

程序导入 `.gff` 或 `.gff3` 文件后，会自动生成两份 TSV 文件：

1. 基因簇坐标文件：`{输入文件名}_gene_cluster.tsv`

```text
ID	source	start	end	strand
```

2. 基因注释对应文件：`{输入文件名}_ID_gene.tsv`

```text
ID	gene
```

## 转换规则

程序只提取 GFF 文件中第 3 列为 `gene` 的记录。

第一份 TSV：

- `ID`：取 GFF 第 9 列属性中的 `Name=`
- `source`：取 GFF 第 1 列
- `start`：取 GFF 第 4 列
- `end`：取 GFF 第 5 列
- `strand`：取 GFF 第 7 列

第二份 TSV：

- `ID`：取第一份 TSV 的 `ID`
- `gene`：取第一份 TSV 的 `ID`

程序会把 Geneious 导出中常见的 `%FF08` 和 `%FF09` 转换为英文括号 `(` 和 `)`。

## 运行环境

- Windows 10 或 Windows 11
- Python 3.10 或更高版本
- 不需要安装第三方 Python 包

程序使用 Python 标准库中的 `tkinter` 构建图形界面。Windows 官方 Python 安装包通常自带 `tkinter`。

## 使用方法

1. 安装 Python 3.10 或更高版本。
2. 下载本项目文件。
3. 双击 `run_gff_converter.bat`。
4. 在界面中选择 Geneious 导出的 GFF 文件。
5. 选择输出文件夹。
6. 根据需要修改两个输出文件名。
7. 点击 `Convert`。

如果双击脚本没有反应，可以在命令行中进入项目文件夹后运行：

```bash
python gff_gene_tsv_ui.py
```

## 文件说明

- `gff_gene_tsv_ui.py`：主程序源码
- `run_gff_converter.bat`：Windows 双击启动脚本
- `README.md`：项目说明文档
- `LICENSE`：开源许可证

## 许可证

本项目使用 MIT License 开源。
