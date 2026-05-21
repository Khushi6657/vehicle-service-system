from app import create_app

print("Starting app...")  # Debug print
app = create_app()
print("App created!")     # Debug print

if __name__ == '__main__':
    app.run(debug=True)