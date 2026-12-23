Install and Uninstall BuildingsPy
=================================

Using uv
--------

You can run Python scripts with *BuildingsPy* or manage it in a project using
`uv <https://docs.astral.sh/uv/>`_.

To run a Python script (such as ``my_script.py``) in an isolated environment
with *BuildingsPy* without creating a virtual environment or project, run

.. code-block:: bash

   uv run --with buildingspy python my_script.py

To add *BuildingsPy* to a ``uv`` project instead, run

.. code-block:: bash

   uv add buildingspy

To remove *BuildingsPy* from a ``uv`` project, run

.. code-block:: bash

   uv remove buildingspy

To run a Python script with the latest development version, run

.. code-block:: bash

   uv run --with "buildingspy@git+https://github.com/lbl-srg/buildingspy.git@master" python my_script.py

To clone *BuildingsPy* for development using ``uv``, run

.. code-block:: bash

   git clone https://github.com/lbl-srg/BuildingsPy.git
   cd BuildingsPy
   uv sync --locked --extra dev
   uv run --locked --extra dev python -m unittest discover buildingspy/tests

Or to run a Python script against a local clone of *BuildingsPy*, run

.. code-block:: bash

   uv run --with-editable /path/to/BuildingsPy python my_script.py
