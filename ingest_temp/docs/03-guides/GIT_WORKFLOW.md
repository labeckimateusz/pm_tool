# Git & GitHub Workflow

## 📋 Szybki Start

### Codzienne commitowanie zmian

```bash
# 1. Zobacz co się zmieniło
git status

# 2. Dodaj pliki do commita
git add .                           # Wszystkie zmiany
git add liewood_wave_optimizer/     # Tylko katalog aplikacji
git add Dockerfile requirements.txt # Konkretne pliki

# 3. Commituj z opisem
git commit -m "feat: Add Docker support with Python 3.12.11"

# 4. Wyślij na GitHub
git push origin develop
```

## 🎯 Konwencje Commit Messages

Używaj prefixów (jak w twoich poprzednich commitach):

```
feat:     - Nowa funkcjonalność
fix:      - Naprawa błędu
refactor: - Refactoring kodu (bez zmian funkcjonalności)
docs:     - Dokumentacja
test:     - Testy
chore:    - Czynności techniczne (dependencies, config)
perf:     - Optymalizacja wydajności
```

### Przykłady:

```bash
git commit -m "feat: Add wave optimization algorithm"
git commit -m "fix: Correct distance calculation for same aisle"
git commit -m "refactor: Improve code structure for better navigability"
git commit -m "docs: Add Docker setup documentation"
git commit -m "chore: Update requirements.txt to Python 3.12 compatible versions"
```

## 🌿 Strategia Branching

### Obecna struktura:
- `develop` - główny branch roboczy (tutaj pracujesz)
- `main`/`master` - produkcja (nie istnieje jeszcze)

### Workflow dla nowych funkcji:

```bash
# 1. Utwórz branch dla nowej funkcji
git checkout -b feature/new-optimizer
# lub
git checkout -b fix/distance-bug

# 2. Pracuj, commituj zmiany
git add .
git commit -m "feat: Implement new optimization strategy"

# 3. Wyślij branch na GitHub
git push origin feature/new-optimizer

# 4. Utwórz Pull Request na GitHub (w przeglądarce)
# GitHub → Your Repository → Pull Requests → New Pull Request

# 5. Po merge: wróć do develop i zaktualizuj
git checkout develop
git pull origin develop
git branch -d feature/new-optimizer  # Usuń lokalny branch
```

## 🔄 Częste Scenariusze

### Scenariusz 1: Codzienne zmiany (Claude Code)

```bash
# Po sesji z Claude Code
git status                              # Zobacz zmiany
git add liewood_wave_optimizer/         # Dodaj kod aplikacji
git commit -m "refactor: Improve picker routing logic"
git push origin develop
```

### Scenariusz 2: Poprawka w Zed/VSCode

```bash
# Drobna zmiana w edytorze
git add file.py
git commit -m "fix: Typo in variable name"
git push origin develop
```

### Scenariusz 3: Docker/Infrastructure update

```bash
git add Dockerfile docker-compose.yml requirements.txt
git commit -m "chore: Update Docker setup for production"
git push origin develop
```

### Scenariusz 4: Zobacz historię zmian

```bash
git log --oneline                       # Kompaktowa lista
git log --graph --oneline --all         # Graficzna historia
git log --author="Mateusz"              # Twoje commity
git show <commit-hash>                  # Szczegóły commita
```

### Scenariusz 5: Cofnij zmiany (OSTROŻNIE!)

```bash
# Cofnij zmiany w pliku (NIE commitowane jeszcze)
git checkout -- file.py

# Cofnij ostatni commit (zachowaj zmiany lokalnie)
git reset --soft HEAD~1

# Cofnij ostatni commit (USUŃ zmiany - OSTROŻNIE!)
git reset --hard HEAD~1

# Cofnij zmiany z staging area
git restore --staged file.py
```

## 📤 GitHub - Synchronizacja

### Wysyłanie zmian

```bash
git push origin develop                 # Wyślij develop branch
git push origin feature/new-feature     # Wyślij feature branch
git push --all                          # Wyślij wszystkie branche
git push --tags                         # Wyślij tagi (wersje)
```

### Pobieranie zmian (jeśli pracujesz na wielu maszynach)

```bash
git pull origin develop                 # Pobierz i merge
git fetch origin                        # Tylko pobierz (bez merge)
git fetch --all                         # Pobierz z wszystkich remote
```

## 🏷️ Versioning (Tagowanie wydań)

```bash
# Utwórz tag dla wersji
git tag -a v1.0.0 -m "Release v1.0.0: Production ready"
git push origin v1.0.0

# Lista tagów
git tag

# Przejdź do konkretnej wersji
git checkout v1.0.0
```

## 🚨 Ratowanie się z problemów

### Problem: Zrobiłem commit na złym branchu

```bash
# Cofnij commit (zachowaj zmiany)
git reset --soft HEAD~1

# Przełącz się na dobry branch
git checkout correct-branch

# Commituj ponownie
git add .
git commit -m "Your message"
```

### Problem: Konflikt podczas pull

```bash
git pull origin develop
# Konflikt!

# 1. Otwórz pliki z konfliktami w edytorze
# 2. Znajdź markery: <<<<<<, =======, >>>>>>>
# 3. Wybierz którą wersję zachować
# 4. Usuń markery

git add .
git commit -m "fix: Resolve merge conflict"
git push origin develop
```

### Problem: Wysłałem wrażliwe dane (.env, hasła)

```bash
# NATYCHMIAST:
git rm --cached .env                    # Usuń z repozytorium
echo ".env" >> .gitignore               # Dodaj do gitignore
git commit -m "chore: Remove sensitive data"
git push origin develop --force         # Force push (OSTROŻNIE!)

# Potem: zmień hasła/klucze, bo są w historii GitHub!
```

## 🔍 Sprawdzanie różnic

```bash
git diff                                # Zmiany nie commitowane
git diff --staged                       # Zmiany w staging area
git diff develop main                   # Różnice między branchami
git diff HEAD~1 HEAD                    # Ostatni commit vs teraz
```

## 📊 Status projektu

```bash
git status                              # Ogólny status
git branch                              # Lista branchy (lokalnych)
git branch -r                           # Lista branchy (remote)
git branch -a                           # Wszystkie branche
git remote -v                           # Skonfigurowane remote
```

## 🎓 Pro Tips

1. **Commituj często** - małe commity łatwiej zarządzać
2. **Opisowe messages** - przyszły Ty będzie wdzięczny
3. **Pull przed push** - zawsze aktualizuj przed wysłaniem
4. **Branch na feature** - izoluj nowe funkcje
5. **Nie commituj .env** - już w .gitignore ✅
6. **Review przed push** - `git diff` przed commitem

## 📱 GitHub Web Interface

### Tworzenie Pull Request:
1. Idź na https://github.com/labeckimateusz/picker_optimization
2. Kliknij "Pull Requests" → "New Pull Request"
3. Wybierz branch: `develop` → (docelowy)
4. Dodaj opis, screenshots
5. Kliknij "Create Pull Request"

### Issues (TODO tracking):
1. "Issues" → "New Issue"
2. Opisz problem/funkcję
3. Przypisz labele: `bug`, `enhancement`, `documentation`
4. Reference w commicie: `git commit -m "fix: Distance bug #42"`

## 🐳 Docker + Git

```bash
# NIE commituj:
- .dockerignore (już w .gitignore)
- volumes/data (jeśli duże pliki)
- .env

# TAK commituj:
- Dockerfile ✅
- docker-compose.yml ✅
- docker-helper.sh ✅
- requirements.txt ✅
```

## 📝 Twój Typowy Dzień

```bash
# Rano
git pull origin develop                 # Zaktualizuj kod

# Podczas pracy
# ... edycja w Claude/Zed ...
git add .
git commit -m "feat: Add new feature X"

# ... więcej pracy ...
git add .
git commit -m "refactor: Improve function Y"

# Wieczorem
git push origin develop                 # Wyślij na GitHub
```

## 🆘 Pomoc

```bash
git help                                # Ogólna pomoc
git help commit                         # Pomoc dla konkretnej komendy
git --version                           # Wersja Git
```

---

**Pamiętaj**: Git to twój safety net - commituj często, opisuj jasno, nie bój się eksperymentować na branchach!
