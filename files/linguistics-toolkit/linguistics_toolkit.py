"""
A command-line toolkit for analyzing text, by Evan Gunderson.
Written in 2022 as a final project, and updated in 2026 to run on current library versions.

Setup (Python 3.10 or higher):
    pip install spacy nltk pypdf requests beautifulsoup4 pandas
    python -m spacy download en_core_web_sm
Run:
    python linguistics_toolkit.py

The word lists that NLTK needs are downloaded the first time you run it.
Task 4 needs prideprej.txt in the same folder.
"""

# Imports
import re 
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
import nltk
import spacy
from spacy import displacy
import json
from pypdf import PdfReader
import requests
from bs4 import BeautifulSoup
import pandas as pd

# Global variables
nlp = spacy.load("en_core_web_sm")   # Load the English language model
for path, name in [("tokenizers/punkt_tab", "punkt_tab"), ("corpora/stopwords", "stopwords"),
                   ("taggers/averaged_perceptron_tagger_eng", "averaged_perceptron_tagger_eng")]:
    try:
        nltk.data.find(path)    # Use the copy already on this computer
    except LookupError:
        nltk.download(name, quiet=True)    # Download it the first time

def menu(): # define the function to display the menu
    print("""
=====================================================
| 1. Capitalize a sentence correctly                |
| 2. Identify if a string is a palindrome           |
| 3. Generate a freq. list of words in a PDF        |
| 4. Pride and Prejudice similes                   |
| 5. People from Linguistics Wikipedia page         |
| 6. Use spaCy to find 78th sentence of wiki page   |
| 7. Generate tree diagram of a sentence            |
| 8. Chunk all NPs, PPs, and VPs from a sentence    |
|                                                   |
| *Type 'q' to quit*                                |
=====================================================""")

""" functions that are used in multiple tasks """
def repeat_task(task): # function to repeat a task
    print("\nThank you for using this program! Would you like to run it again? (y/n)")   # Ask the user if they would like to run the task again
    again = input("Enter your selection: ")   # Get the user's selection
    if again == 'y':    # If the user selects 'y', run the task again
        print("Thank you! Returning to the task...\n")  # Display a message
        return task()   # Run the task
    elif again == 'n':  # If the user selects 'n', return to the main menu
            print("Thank you! Returning to the main menu...\n")  # Display a message
    else:   # If the user enters anything other than 'y' or 'n', display an error message and ask the user to try again
        print("You must enter a 'y' or an 'n'!")    # Display an error message
        repeat_task(task)   # Run the function again

def is_correct_task(task): # function to check if the user is on the correct task
    print(f"Is this the correct task? (y/n)") # Ask the user if this is the correct task
    correct_task = input("Enter your selection: ")  # Get the user's selection
    if correct_task == 'y': # If the user selects 'y', start the task
        print("Thank you! Now starting the task...")    # Display a message
        return task()   # Run the task
    elif correct_task == 'n':   # If the user selects 'n', return to the main menu
        print("Thank you! Returning to the main menu...\n")   # Display a message
    else:   # If the user enters anything other than 'y' or 'n', display an error message and ask the user to try again
        print("You must enter a 'y' or an 'n'!")    # Display an error message
        is_correct_task(task)  # Run the function again

""" Task 1: Capitalize a sentence correctly"""
def capitalize(string): # function to capitalize the appropriate characters in a string
    string = string[:1].upper() + string[1:]    # capitalize the first character in the string
    string = re.sub(r'([.!?]) ([a-z])', lambda x: x.group(1) + ' ' + x.group(2).upper(), string)    # Capitalize the first non-space character after a '.', '!' or '?'
    flag = True    # While loop flag
    while flag == True:    # While loop to capitalize the 'i' if it is both preceded and followed by a space
        search_for_i = re.search(r' ([i]) ', string)   # Search for the 'i' in the string
        if search_for_i:    # If the 'i' is found, capitalize it
            string = re.sub(r' ([i]) ', lambda x: ' ' + x.group(1).upper() + ' ', string)   # Capitalize the 'i' if it is both preceded and followed by a space
        else:   # If the 'i' is not found, set the flag to False
            flag = False    # Set the flag to False to exit the while loop
    return string    # Return the string

def run_capitalize(): # function to run the capitalize function
    sentence = input("Enter a sentence: ")    # Get the user's sentence
    capitalized_sentence = capitalize(sentence)    # Capitalize the sentence
    print(f"Here is your capitalized sentence:\n\n'{capitalized_sentence}'")    # Return the capitalized string

def ui_capitalize():    # function to display the user interface for task 1
    print("""
================================================================================================          
*** Welcome to the capitalizer! ***
This task will correctly capitalize a sentence. 
================================================================================================""")
    is_correct_task(run_capitalize) # Check if the user is on the correct task
    repeat_task(run_capitalize) # Check if the user would like to run the task again

""" Task 2: Identify if a string is a palindrome """
def is_palindrom(string): # function to identify if a string is a palindrome
    string = string.lower()    # Convert the string to lower case
    string = re.sub(r'[^a-z]', '', string)    # Remove all non-alphabetical characters
    if string and string == string[::-1]:    # If the string is equal to the reverse of the string, it is a palindrome
        return True    # Return True
    else:    # If the string is not equal to the reverse of the string, it is not a palindrome
        return False    # Return False

def run_palindrom():
    string = input("Enter a string to check if it is a palindrome: ")   # Get a string from the user
    if is_palindrom(string):    # If the string is a palindrome, display a message to the user
        print(f"\n{string} is a palindrome!")   # Display a message to the user
    else:
        print(f"\n{string} is not a palindrome.")
    
def ui_palindrome():    # function to display the user interface for task 2
    # code for user interaction with the palindrome task
    print("""
================================================================================================          
*** Welcome to the palindrome identifier! ***
This task will identify if a string is a palindrome.
================================================================================================
""")
    is_correct_task(run_palindrom)  # Check if the user is on the correct task
    repeat_task(run_palindrom)  # Check if the user would like to run the task again

""" Task 3: Generate a reverse order freq. list of words in a PDF """
def read_pdf(path):  # Function to read a pdf file and extract the text
    reader = PdfReader(path)  # Read the pdf
    return "\n".join(page.extract_text() for page in reader.pages)   # Return the text of every page

def tokenize(text):   # Function to tokenize the text into words
    tokens = word_tokenize(text)   # Tokenize the text into words
    return tokens   # Return the tokens

def remove_stopwords(text):   # Function to remove stopwords from the text
    stops = stopwords.words('english')   # Define stopwords to remove from the list
    no_stops = [word for word in text if word.lower() not in stops]   # Remove stopwords from the text
    return no_stops   # Return the text without stopwords

def expand_contractions(text) -> list:   # Function to expand contractions
    contractions = {   # Define a dictionary of contractions to expand
        "ain't": "am not","aren't": "are not","can't": "cannot","can't've": "cannot have","'cause": "because",
        "could've": "could have","couldn't": "could not","couldn't've": "could not have","didn't": "did not",
        "doesn't": "does not","don't": "do not","hadn't": "had not","hadn't've": "had not have","hasn't": "has not",
        "haven't": "have not","he'd": "he had","he'd've": "he would have","he'll": "he shall","he'll've": "he shall have",
        "he's": "he has","how'd": "how did","how'd'y": "how do you","how'll": "how will",
        "how's": "how has","i'd": "I had","i'd've": "I would have"
    }
    text = [contractions[word] if word in contractions else word for word in text]   # Expand all contractions in the text
    return text  # Return the text with expanded contractions
        
def clean_text(text) -> list:   # Function to clean the text
    text = [word.lower() for word in text]   # Convert all text to lower case
    text = [re.sub(r'[^a-z]', '', word) for word in text]   # Remove all non-alphabetical characters
    text = [word for word in text if word != '']   # Remove all empty strings
    cleaned_text = text   # Set the cleaned text to the text
    return cleaned_text  # Return the cleaned text

def frequency_list(text):    # Function to create a frequency list of words and sort it in reverse order
    freq_list = {}    # Define an empty dictionary
    for word in text:    # For each word in the text
        if word in freq_list:    # If the word is already in the dictionary
            freq_list[word] += 1    # Increment the count
        else:    # If the word is not in the dictionary
            freq_list[word] = 1    # Add the word and set the count to 1
    freq_list = sorted(freq_list.items(), key=lambda x: x[1], reverse=True)    # Sort the dictionary in reverse order
    return freq_list    # Return the sorted dictionary

def to_json(freq_list):    # Function to convert the frequency list to a JSON file
    with open("freq_list.json", "w") as f:    # Open the JSON file
        json.dump(freq_list, f)    # Write the frequency list to the JSON file

def run_freq_list():    # Function to run the frequency list task
    path = input("Enter the path of a PDF: ").strip().strip('"')   # Get the PDF from the user
    try:
        text = read_pdf(path)    # Read the text from the pdf
    except Exception as error:
        print(f"Could not read that PDF: {error}")
        return
    expanded = " ".join(expand_contractions(text.lower().replace("\u2019", "'").split()))    # Expand contractions before the words are split up
    tokens = [word for word in tokenize(expanded) if not word.startswith("'") and word != "n't"]    # Tokenize, and drop pieces of contractions
    cleaned_text = clean_text(remove_stopwords(tokens))    # Remove stopwords and clean the text
    freq_list = frequency_list(cleaned_text)    # Create a frequency list of words
    to_json(freq_list)    # Convert the frequency list to JSON
    for word, count in freq_list[:10]:    # Show the ten most common words
        print(f"{count:6} {word}")
    print("The frequency list has been created and saved as 'freq_list.json'!")

def ui_freq_list():    # Function to handle user input for the frequency list task
    print("""
================================================================================================          
*** Welcome to the frequency list task! ***\n
This task will create a frequency list of the words in a PDF and save it as a JSON file.
================================================================================================""")
    is_correct_task(run_freq_list)    # Run the frequency list task if it is the desired task
    repeat_task(run_freq_list)    # Run the frequency list task again if the user wants to
    
""" Task 4: Pride and Prejudice find similes """
def find_similes(text):
  similes = []
  # Use a regular expression to find similes in the form "X is/was/were/are like/as Y"
  pattern = re.compile(r"\b(\w+) (is|was|were|are) (like|as) (\w+)\b")  # Create a pattern object
  matches = pattern.finditer(text)  # Find all matches in the text
  # Loop through the matches and add the sentences containing the similes to the list
  for match in matches: # Loop through the matches
    # Find the start and end indices of the sentence containing the simile
    start_index = text.rfind(".", 0, match.start()) + 1 # Find the last period before the match
    end_index = text.find(".", match.end()) # Find the next period after the match
    # Add the sentence containing the simile to the list of similes
    similes.append(text[start_index:end_index]) # Add the sentence to the list
  return similes    # Return the list of similes

def open_file():    # Open the file and read the text
    with open("prideprej.txt", "r", encoding="utf-8") as f:   # Open the file
            text = f.read()  # Read the text
            similes = find_similes(text)    # Find the similes
            return similes  # Return the list of similes

def output_file():  # Write the similes to a file
    similes = open_file()  # Open the file and read the text
    with open("similes.txt", "w", encoding="utf-8") as f: # Open the file
        for simile in similes:  # Loop through the similes
            f.write("Simile found: " + str(simile) + "\n")  # Write the simile to the file
    print(f"Found {len(similes)} possible similes and saved them as 'similes.txt'.")
        
def ui_pride_and_prejudice():    # Function to handle user input for the pride and prejudice task
    print("""
================================================================================================
*** Welcome to the pride and prejudice task! ***\n
This task will find similes in the text file 'prideprej.txt' and output them to a file.
In efforts to save time, instead of using a more complex method of heuristics to find similes,
or training a machine learning model to find similes, this task utilizes a regular expression
to find similes in the form "X is/was/were/are like/as Y".
================================================================================================""")
    is_correct_task(output_file)    # Run the pride and prejudice task if it is the desired task
    repeat_task(output_file)    # Run the pride and prejudice task again if the user wants to

""" Task 5: Find people listed on the linguistics wikipedia page """
def read_wiki():    # Function to read the text from the wikipedia page
    try:    # Try to read the text from the wikipedia page
        wiki_url = "https://en.wikipedia.org/wiki/Linguistics"    # Define the url
        response = requests.get(wiki_url, headers={"User-Agent": "linguistics-toolkit/1.0"}, timeout=30)    # Get the response from the url
        response.raise_for_status()    # Stop if Wikipedia refused the request
        soup = BeautifulSoup(response.text, "html.parser")    # Create a soup object
        text = " ".join(p.get_text() for p in soup.find_all("p"))    # Get the text of the paragraphs
        return text    # Return the text
    except requests.RequestException:    # If the text cannot be read
        print("Error reading the text from the wikipedia page")   # Print an error message
        return ""
        
def get_people(text):    # Function to get the people from the text
    doc = nlp(text)    # Create a spaCy document
    people = []    # Define an empty list
    for ent in doc.ents:    # For each entity in the document
        if ent.label_ == "PERSON":    # If the entity is a person
            people.append(ent.text)    # Append the entity to the list
        else:   # If the entity is not a person
            continue    # Continue to the next entity
    return people    # Return the list

def remove_linguistics(people):   # Function to remove the word linguistics from the list
    people = [person for person in people if person.lower() != "linguistics"]    # Remove the word linguistics from the list
    return people    # Return the list

def people_frequency_list(people):    # Function to create a frequency list of people
    freq_list = {}    # Define an empty dictionary
    for person in people:    # For each person in the list
        if person in freq_list:    # If the person is already in the dictionary
            freq_list[person] += 1    # Increment the count
        else:    # If the person is not in the dictionary
            freq_list[person] = 1    # Add the person and set the count to 1
    freq_list = sorted(freq_list.items(), key=lambda x: x[1], reverse=True)    # Sort the dictionary in reverse order
    return freq_list    # Return the sorted dictionary

def top_ten_people(freq_list):    # Function to print the top ten people
    print("The top ten people in linguistics are:")
    for i in range(min(10, len(freq_list))):    # For the first ten items in the list
        print(f"{i+1}. {freq_list[i][0]}")    # Print the person

def run_people():   # Function to run the people task
    text = read_wiki()    # Read the text from the wikipedia page
    people = get_people(text)    # Get the people from the text
    people = remove_linguistics(people)    # Remove the word linguistics from the list
    freq_list = people_frequency_list(people)    # Create a frequency list of people
    top_ten_people(freq_list)    # Print the top ten people

def ui_people():    # Function to run the people task from the user interface
    print("""
================================================================================================          
*** Welcome to the people task! ***\n
This task will extract all PERSON-type entities from the linguistics 
Wikipedia page and generate a frequency list of those entities.
Along with the frequency list, the top ten people in linguistics will be printed.
================================================================================================""")
    is_correct_task(run_people)   # Run the people task
    repeat_task(run_people)    # Ask the user if they want to repeat the task
    
""" Task 6: Display the dependency parse for the 78th sentence of the linguistics wikipedia page """""
def get_sentence():    # Return the 78th sentence
    wiki = read_wiki()    # Read the text from the wikipedia page
    sentences = sent_tokenize(wiki)    # Tokenize the text into sentences
    return sentences[77] if len(sentences) > 77 else None    # Return the 78th sentence
    
def display_dependency_parse(sentence):    # Function to display the dependency parse
    doc = nlp(sentence)    # Create a Doc object from the sentence
    results = []    # Create an empty list to store the results
    for token in doc:    # For each token in the sentence
        result = [token.text, token.dep_, token.head.text, token.head.pos_, [child for child in token.children]]    # Create a list with the token, dependency, head, head part of speech, and children
        results.append(result)    # Add the result to the list
    df = pd.DataFrame(results, columns=["Token", "Dependency", "Head", "Head POS", "Children"])    # Create a DataFrame from the list of results
    return df    # Return the DataFrame

def run_dependency_parse():    # Function to run the dependency parse task
    sentence = get_sentence()    # Get the 78th sentence
    if sentence is None:
        return
    print(sentence)
    dependency_parse = display_dependency_parse(sentence)    # Display the dependency parse
    print(dependency_parse)    # Print the dependency parse

def ui_dependency_parse():    # Function to run the dependency parse task from the user interface
    print("""
================================================================================================
*** Welcome to the dependency parse task! ***\n
This task will display the dependency parse for the 78th sentence of the linguistics Wikipedia page.
================================================================================================""")
    is_correct_task(run_dependency_parse)    # Run the dependency parse task
    repeat_task(run_dependency_parse)    # Ask the user if they want to repeat the task
    
""" Task 7: Generate a tree diagram from a hardcoded sentence """
# second attempt at the tree diagram this time using displacy, the original code was unable to run with nltk for some reason
def generate_tree_diagram(sentence):    # Function to generate a tree diagram using displacy
    doc = nlp(sentence)    # Create a spaCy document
    tree = displacy.render(doc, style="dep", jupyter=False)    # Render the tree diagram
    with open("tree.html", "w", encoding="utf-8") as f:   # Write the tree diagram to a file
        f.write(tree)   # Write the tree diagram to the file

def run_tree_diagram():    # Function to run the tree diagram task
    sentence = input("Enter a sentence, or press Enter for the example: ") or "John believes that Mary loves him."    # Define the sentence
    generate_tree_diagram(sentence)    # Generate the tree diagram
    print("The diagram has been saved as 'tree.html'. Open it in a browser.")

def ui_tree_diagram():  # Function to display the ui for the tree diagram task
    print("""
================================================================================================
*** Welcome to the tree diagram task ***\n
This task will generate a tree diagram for a sentence and save it as 'tree.html'.
================================================================================================""")
    is_correct_task(run_tree_diagram)   # Check if it is the correct task
    repeat_task(run_tree_diagram)   # Ask if the user wants to repeat the task
    
""" Whooooo! Last task! Task 8: Chunk a sentence into all NPs, PPs, and VPs """        
def chunk_sentence(sentence):   # Function to chunk a sentence using NLTK            # I had to look up the grammar for this one
    grammar = r"""           # Define the grammar
NP: {<DT|JJ|NN.*>+}          # Chunk sequences of DT, JJ, NN
PP: {<IN><NP>}               # Chunk prepositions followed by NP
VP: {<MD>?<VB.*><NP|PP>*}    # Chunk verbs followed by optional modals, NP or PP
"""
    tokens = word_tokenize(sentence)    # Tokenize the sentence
    tagged = nltk.pos_tag(tokens)    # Tag the tokens
    chunker = nltk.RegexpParser(grammar)    # Create a chunker
    chunks = chunker.parse(tagged)    # Parse the tagged tokens
    return chunks    # Return the chunks
    
def run_chunk_sentence():    # Function to run the chunk sentence task
    sentence = input("What sentence do you want to chunk?\n")    # Define the sentence
    chunks = chunk_sentence(sentence)    # Chunk the sentence
    print(chunks)    # Print the chunks
    try:
        chunks.draw()    # Draw the chunks in a window
    except Exception:
        chunks.pretty_print()    # Print them instead if there is no window to draw in

def ui_chunk_sentence():    # Function to display the ui for the chunk sentence task
    print("""
================================================================================================
*** Welcome to the chunk sentence task ***\n
This task will chunk a user inputed sentence into all NPs, PPs, and VPs
================================================================================================""")
    is_correct_task(run_chunk_sentence)
    repeat_task(run_chunk_sentence)

""" Main program loop """ 
def main():   # Main function
    print("\n\n\n*** Welcome to the final project! ***\n")
    mainflag = True  # Set the main flag to true
    while mainflag == True: # While the main flag is true
        menu()  # Call the menu function
        print("Enter a number to select a task or 'q' to quit.")    # Print the menu
        selection = input("Enter your selection: ")   # Get the user's selection
        match selection:    # Match the user's selection
            case '1':   # If the user selected task 1
                ui_capitalize()   # Call the ui_capitalize function
            case '2':   # If the user selected task 2
                ui_palindrome()  # Call the ui_palindrome function
            case '3':   # If the user selected task 3
                ui_freq_list()  # Call the ui_freq_list function
            case '4':   # If the user selected task 3
                ui_pride_and_prejudice()   #  Call the ui_pride_and_prejudice function
            case '5':   # If the user selected task 5
                ui_people()   # Call the ui_people function
            case '6':   # If the user selected task 6
                ui_dependency_parse()   # Call the ui_dependency_parse function
            case '7':   # If the user selected task 7
                ui_tree_diagram()
            case '8':   # If the user selected task 8
                ui_chunk_sentence()   # Call the ui_chunk_sentence function
            case 'q':   # If the user selected to quit
                print("Thank you for using this program! Goodbye!")  # Print a goodbye message
                mainflag = False    # Set the main flag to false
            case _:   # If the user selected an invalid option
                print("Invalid selection. Please try again.")   # Print an error message
                
if __name__ == '__main__':  # If the program is being run directly
    main()  # Call the main function
