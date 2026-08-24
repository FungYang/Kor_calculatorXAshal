#!/usr/bin/env python3

import threading
import time
import tkinter as tk
from tkinter import messagebox

# Importa TUTTO da common
from common import *

# Importa la GUI
from ashal_optimizer_gui import OptimizerGUI


# ================================================================
# MAIN
# ================================================================

def main():
    root = tk.Tk()
    optimizer = Optimizer()
    gui = OptimizerGUI(
        root,
        optimizer=optimizer,
        select_ids=SELECT_IDS,
        set_names=SET_NAMES,
    )
    root.mainloop()


if __name__ == "__main__":
    main()