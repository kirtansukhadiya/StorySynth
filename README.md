# StorySynth
This software is perfect for book lovers of any genre. It provides detailed summaries, character insights, and theme analyses, helping readers explore novels more deeply. Whether you're a casual reader or a literature enthusiast, this tool enhances your understanding and enjoyment of books.
GoodReads is used to fetch details.
#### In progress*

### Basic model (base)
This will have feature as in summary of book, character details, rating of the book, and where you can get it.

### How to run
```
pip install requests beautifulsoup4 lxml openai
export GEMINI_API_KEY="your key"
python3 main.py
```
Enter a book name, then choose Details (from GoodReads) or Summary (plot, main characters and themes, written by Google Gemini). Only Summary needs the API key, which you can create for free at https://aistudio.google.com/apikey.

### Future model (vision)
Account creation, Interaction between users

### Limitations
Summaries use Gemini's free tier, which limits how many you can make per minute and per day. Google may use free tier requests to improve its products. 