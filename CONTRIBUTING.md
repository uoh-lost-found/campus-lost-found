# Git rules
1. `main` aur `develop` par direct push nahi.
2. Har task ke liye issue, har issue ke liye branch.
3. Commit message saaf ho: `feat: add lost item form`
4. Pull Request `develop` mein, description mein `Closes #<issue-number>`.
5. Merge se pehle kam az kam 1 teammate ka review.
6. Passwords, API keys ya `.env` kabhi commit nahi.

```bash
git switch develop
git pull
git switch -c feature/1-lost-item-form
# kaam karein
git add .
git commit -m "feat: add lost item form"
git push -u origin feature/1-lost-item-form
```
