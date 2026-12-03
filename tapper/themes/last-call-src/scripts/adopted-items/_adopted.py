"""What the scripts of this folder share: the step's two folders, and the kept runway scripts.

gp runs a script step in a fresh folder: in/ (the declared inputs, GP_ELEMENT_IN), out/ (empty, the working
folder, GP_ELEMENT_OUT) and script/ (a read-only copy of this folder), with HOME set to that folder
(docs/formats/element.md, "A script step"). kept/ holds byte copies of the runway scripts whose own code a
script here runs (drinkmug.py with the drinkers.py it imports, and paintings16.py for its flood); importing
them reads no file. By hand, LEFT_IN and LEFT_OUT name the two folders. Nothing outside them is read or
written, and nothing is fetched. No picture of the original game is read by any script of this folder.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.environ.get('GP_ELEMENT_IN') or os.environ.get('LEFT_IN') or ''
OUT = os.environ.get('GP_ELEMENT_OUT') or os.environ['LEFT_OUT']
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, 'kept'))
