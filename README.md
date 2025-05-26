# Sirio_app

## 📦 Overview

Sirio_app is a Django REST Framework–based backend application designed to manage tasks, objectives, and users in a modular system.

---

## 📥 Installation

### 1. Clone the Repository

```bash
git clone https://gitlab.etsisi.upm.es/sirio_project/sirio_app.git
cd sirio_app
```

---

### 2. Install System Dependencies

Install required APT packages (system-level libraries and tools):

```bash
sudo apt update
xargs -a apt-packages.txt sudo apt install -y
```

> ℹ️ `apt-packages.txt` contains the list of required packages such as `build-essential`, `libpq-dev`, `python3-dev`, `python3-venv`, etc.

To **generate** or **update** this file from your current system setup:

```bash
comm -23 \
  <(apt-mark showmanual | sort) \
  <(gzip -cd /var/log/installer/initial-status.gz | awk '/^Package: / { print $2 }' | sort) \
  > apt-packages.txt
```

---

### 3. Set Up Python Virtual Environment

Create and activate a virtual environment for the project:

```bash
python3 -m venv venv
source venv/bin/activate
```

---

### 4. Install Python Dependencies

Install all required Python packages from `requirements.txt`:

```bash
pip install -r requirements.txt
```

To generate this file from your current environment:

```bash
pip freeze > requirements.txt
```

---

### 5. Run Migrations and Start the Development Server

Create your own version of the ***local_settings_default.py***
in the same folder (***ABvX***) with the name ***local_settings.py***.

Include inside the database connection and the IP of your choice
(for development purposes you may use your machine IP).

Make and do the migrations to the MySQL Server

```bash
python manage.py makemigrations user_app
python manage.py migrate
```

Then create a superuser account:

```bash
python manage.py createsuperuser
```

Follow the prompts to enter a **username**, **email**, and **password**.

Finally, start the development server:

```bash
python manage.py runserver <your-ip>:8000
```

You can now access the API at:

```
http://<your-ip>:8000/
```

---

## 🧪 Development Checklist

- [ ] [Create or upload files](https://docs.gitlab.com/ee/user/project/repository/web_editor.html#create-a-file)
- [ ] [Add files using the command line](https://docs.gitlab.com/ee/gitlab-basics/add-file.html#add-a-file-using-the-command-line)

```bash
cd existing_repo
git remote add origin https://gitlab.etsisi.upm.es/sirio_project/sirio_app.git
git branch -M main
git push -uf origin main
```

- [ ] [Set up project integrations](https://gitlab.etsisi.upm.es/sirio_project/sirio_app/-/settings/integrations)
- [ ] [Invite collaborators](https://docs.gitlab.com/ee/user/project/members/)
- [ ] [Create merge requests](https://docs.gitlab.com/ee/user/project/merge_requests/creating_merge_requests.html)

---

## ⚙️ Configuration

Set up environment-specific settings in `.env` or inside `settings.py`, such as:

- Database credentials
- `DEBUG=True` for development
- JWT secret keys

---

## ✅ Usage

All API endpoints are exposed under:

```
http://<your-ip>:8000/
```

Use a tool like Postman or `curl` to interact with authenticated endpoints.

---

## 📁 File Summary

- `requirements.txt`: Python package dependencies
- `apt-packages.txt`: APT package dependencies

---

## 🙋 Support

For help, contact the project maintainers or open an issue in GitLab.

---

## 🚧 Roadmap

Future features might include:

- Admin dashboard
- Notification system
- Task dependencies

---

## 👥 Contributing

1. Fork this repository.
2. Create a new branch:  
   `git checkout -b feature/your-feature`
3. Make your changes and commit:  
   `git commit -am 'Add feature'`
4. Push to the branch:  
   `git push origin feature/your-feature`
5. Create a Merge Request.

---

## ✍️ Authors and Acknowledgments

See commit history for contributors. Contributions welcome!

---

## 📜 License

MIT Licence

---

## 💤 Project Status

Currently in active development. Contributions welcome!

