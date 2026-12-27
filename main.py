from proxy import *
from bs4 import BeautifulSoup #for webscrapping
import requests 
from openai import OpenAI #Gemini works with the openai library
import openai

def book_name(): 
    try:    #if the book name matches to any book in the website this block will get run
        print("This results are from website Goodreads")
        url_Book_Name = (str(Book_Name.replace(' ','+'))) #for making url
        url = ("https://www.goodreads.com/search?utf8=✓&q="+url_Book_Name+"&search_type=books") #creating url
        #print(url)
        response = requests.get(url, headers=headers, cookies=cookies)
        soup = BeautifulSoup(response.content, 'lxml')
        book = soup.find('a', class_ = 'bookTitle').text.replace('\n','')
        author_name = soup.find('a', class_ = "authorName").text
        rating_of_book = soup.find('span', class_ = "minirating").text.replace('—',"which is average of")
        publish_date = soup.find('span', class_="greyText smallText uitext")#replace('\n','').replace(' ','',14) #parent
        publish_date.span.clear()
        publish_date.a.clear()
        publish_date_text = (publish_date).text.replace('\n','').replace('—','').replace("                              published","Pulished in:- ").replace('               ',' ')
        print("Name:- "+book) 
        print("Author's Name:- "+author_name)
        print("Rating of the book out of 5:- "+rating_of_book)
        print(publish_date_text)

    except AttributeError: #if there is no book of the same name of book on website the program will start again using this block of code
        print("No book found:)\nPlease re-enter the name with corret spelling")
        book_info_needed()

def find_book(name): #returns (title, author) of the best match on Goodreads, or None if there is no match
    response = requests.get("https://www.goodreads.com/search", params={"q": name, "search_type": "books"},
                            headers=headers, cookies=cookies, timeout=15)
    if response.status_code != 200: #Goodreads sends an empty 202 page when it is blocking automated searches
        raise requests.RequestException(f"Goodreads returned status {response.status_code}")
    soup = BeautifulSoup(response.content, 'lxml')
    title = soup.find('a', class_ = 'bookTitle')
    author = soup.find('a', class_ = 'authorName')
    if title is None or author is None:
        return None
    return title.text.strip(), author.text.strip()

SUMMARY_PROMPT = """You help readers explore books. Write about the book the user names, using these plain text sections:

Summary: 2-3 short paragraphs covering the main plot or argument. Do not give away the ending.
Main characters: one line each, saying who they are and what drives them. For non-fiction, list the key ideas instead.
Themes: 3-5 themes, one line each, saying how the book explores them.

Do not use markdown. If you do not know this book, say so instead of guessing."""

GEMINI_URL = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
GEMINI_MODEL = "gemini-3.8-flash" #has a free tier

def Summary(x): #finds the book on Goodreads, then asks Gemini for its summary, characters and themes
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Summaries need a free Gemini API key. Create one at https://aistudio.google.com/apikey, set GEMINI_API_KEY and try again.")
        return

    try:
        match = find_book(x)
    except requests.RequestException: #Goodreads is unavailable, so use the name as it was typed
        book = x
    else:
        if match is None:
            print("No book found:)\nPlease re-enter the name with correct spelling")
            book_info_needed()
            return
        book = f"{match[0]} by {match[1]}"

    print(f"\nWriting a summary of {book}...\n")
    try:
        response = OpenAI(api_key=api_key, base_url=GEMINI_URL).chat.completions.create(
            model=GEMINI_MODEL,
            messages=[
                {"role": "system", "content": SUMMARY_PROMPT},
                {"role": "user", "content": book}
            ]
        )
    except openai.RateLimitError:
        print("You have reached Gemini's free limit. Wait a minute and try again. If it still fails, the daily limit resets at midnight Pacific time.")
    except openai.APIConnectionError:
        print("Could not reach Gemini. Check your internet connection and try again.")
    except openai.APIError as error:
        if "valid API key" in error.message or "API key not valid" in error.message: #Gemini reports a bad key as a general 400 error
            print("Gemini rejected the API key. Check GEMINI_API_KEY.")
        else:
            print("Gemini could not write the summary:", error.message)
    else:
        print(response.choices[0].message.content or "Gemini returned an empty summary. Please try again.")

def book_info_needed():
    global Book_Name, options
    Book_Name = input("Enter the book name: ")
    Book_Name = Book_Name.lower()
    options = input("What output do you desire?\n1. Details\n2. Summary\n=> ").strip().lower()

    if options == "1" or options == "details":
        book_name()
    elif options == "2" or options == "summary":
        Summary(Book_Name)
    else:
        print("Invalid option. Please enter '1' or '2'.")

book_info_needed() #starts the program
