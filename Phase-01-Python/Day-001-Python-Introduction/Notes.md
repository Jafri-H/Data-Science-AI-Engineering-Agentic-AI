# Day 001 — Python Introduction and Environment Setup

Phase 1: Python Programming & Software Engineering | 3.5 hours

## 1. Python fundamentals
Python is a high-level, general-purpose programming language. High-level means that many hardware details, such as registers and memory addresses, are abstracted. General-purpose means it supports many domains: data science, ML, deep learning, generative AI, agents, DevOps, web development, cybersecurity and data engineering.

| Library | Purpose |
|---|---|
| NumPy | Numerical computation |
| Pandas | Data manipulation |
| Matplotlib, Seaborn | Visualization |
| SciPy | Scientific computation |
| Scikit-learn | Machine learning |
| PyTorch | Deep learning |
| Transformers | Pretrained models |
| LangChain, LangGraph | LLM applications and agent workflows |
| FastAPI | APIs |

## 2. Execution architecture
In standard CPython, source code is compiled to bytecode and executed by the Python virtual machine. Bytecode is not native CPU machine code. Python is commonly described as interpreted, but CPython includes a compilation step.

`Source code → bytecode compiler → bytecode → virtual machine → output`

```python
import dis
dis.dis('print("Hello, Python!")')
```
The dis module displays bytecode; exact instructions depend on the Python version.

## 3. Development tools
| Tool | Meaning |
|---|---|
| Python | Language and its implementation |
| Anaconda | Distribution of Python and data science tools |
| Conda | Package and environment manager |
| pip | Python package installer |
| Jupyter Notebook | Interactive coding interface |
| Kernel | Process executing notebook code and maintaining state |
| Library | Reusable code |
| Environment | Isolated interpreter and/or dependencies |

Separate environments reduce dependency conflicts between projects.

## 4. Windows environment setup
Run these commands in Anaconda Prompt, one at a time. Reuse an existing environment if already configured.

```bash
python --version
conda --version
conda env list
conda create -n ai-engineering python=3.12 -y
conda activate ai-engineering
python -m pip install ipykernel
python -m ipykernel install --user --name ai-engineering --display-name "Python (AI Engineering)"
jupyter kernelspec list
```
`--version` displays a version; `-n` names the environment; `python=3.12` selects the version; `-y` confirms installation; `-m` runs a module; `--user` registers the kernel for the current user. The asterisk in the environment list marks the active environment. If Jupyter is not available in the new environment, run the kernelspec command from the existing base environment.

Select Python (AI Engineering) in Jupyter and verify:
```python
import sys
print(sys.version)
print(sys.executable)
```
Python 3.12 is the proposed initial version, not a requirement for every future project.

## 5. Python syntax
The print function displays values. Its common parameters are `sep` (separator, default space) and `end` (ending, default newline).
```python
print("Hello, World!")
print(100)
print(200)
print(10 + 20)
print(50 - 10)
print(5 * 4)
print(100 / 5)
print("Python", "SQL", "Machine Learning")
print("Python", "SQL", "Machine Learning", sep=" | ")
print("Data Science", end=" - ")
print("Artificial Intelligence")
```
Arithmetic results are 30, 40, 20 and 20.0. Division with `/` produces a float here.

Comments begin with `#` and explain intent rather than repeat code.
```python
# Combine the training and testing sample counts
print(10 + 20)
```
Python is case-sensitive: `Print("Hello")` normally raises NameError. Indentation defines blocks; PEP 8 recommends four spaces per level.
```python
if True:
    print("Python is working")
```
Removing the indentation raises IndentationError. Missing closing quotes cause SyntaxError.

## 6. GitHub documentation
From the intended repository, review files before staging. Do not commit credentials or environments.
```bash
git status
git add .
git commit -m "Day 001: Python - Introduction and environment setup"
git push origin main
```
These commands assume an initialized repository with a configured remote and main branch.
