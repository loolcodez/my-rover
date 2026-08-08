# Makefile for LeWanSoul Project

.PHONY: install run clean

# Install dependencies using Poetry
install:
	poetry install

# Clear terminal and run the application
run:
	clear && poetry run python app/main.py

# Clean up any generated files or cache
clean:
	poetry env remove $(shell poetry env info --path)
	rm -rf __pycache__
	rm -rf app/__pycache__
	rm -rf app/pylx16a/__pycache__
