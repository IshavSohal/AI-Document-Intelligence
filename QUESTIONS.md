# ishav_resume.txt
Q: What experience does Ishav have with Docker?
- Ishav has used a Docker swarm for his Bitly project
  - In particular, he used Docker swarm to orchestrate the various services, like Cassandra, Redis and the Flask API
- Ishav has used Docker to containerize and test the backend of his Zoomer project
- Ishav has used Docker to run his Six Degrees of Kevin Bacon Project


Q: What experience does Ishav have with Google Cloud Platform?
- Ishav does not seem to have any experience with GCP

Q: What experience does Ishav have with AWS?
- Ishav has used AWS to deploy his r/Place project
- He defined a WebSocket API Gateway to handle real-time client connections, disconnections, and board updates
- He implemented HTTP API Gateway to send current board state to new users
- He used SQS to decouple board updates from DynamoDB persistent storage, improving throughput by 29%
- He utilized ElastiCache to store the latest board state and track active users


Q: What do you know about Ishav? How can I contact him?
- Ishav is a recent Computer Science graduate from UofT
- He has a GPA of 3.65
- He received the Dean’s List Scholar award for: 2021-2022, 2022-2023, 2023-2024 (Cumulative GPA of 3.5 or higher)
- He received an Entrance Scholarship: Merit for being one of University’s most outstanding/academically accomplished new students
- He currently works at FGF Brands as an AI solutions Engineer
  - ...
- He also worked at ECCC as a Software Developer
- Here is his contact info:
  - Email: ishavsohal1@gmail.com
  - Phone: 647-787-2609
  

# MrBeast.pdf
Q: How does MrBeast approach growing and going viral on Youtube?
- Chunks selected frequenty include terms "YouTube" or "MrBeast"

Q: Which three metrics does MrBeast identify as important for video virality?

Q: Someone owes me a deliverable in five days, and I can’t progress without it. Should I wait until the deadline to follow up?

Q: How could replacing a cash prize with snacks make a video cheaper and more entertaining?
- Lots of irrelevant chunks are found, each with a similarity score of .75+. Need to set theshold

Q: Why should sponsorship segments be treated as entertainment rather than interruptions?
- The two most relevant chunks get similarity scores of 0.78 - 0.79
- These two chunks, together, answer the question
- Once we combine chunks that have a sentence split across two pages, this may change...
- Then again, these two chunks dont explain why sponsorships should be treated as entertainment with words alone. They have
  images depicting the effect of boring sponsorship segments
- If we can extract the images and attach them to requests, this could be resolved (maybe)

Q: What makes something a critical component, and what should someone do if it is at risk?
- Got the relevant chunk
- Also some chunks from Mastery were found, but not included

Q: How does MrBeast go about managing employees?

Q: With his experience and skillset, how can Ishav go viral on Youtube? (mixed with ishav_resume.txt)

Q: How did MrBeast amass his large following on YT?

Q: What does MrBeast recommend for new employees starting out?
- Chunks selected include direct, applicable advice MrBeast is giving to the readers (new employees)


# Mastery_sample.pdf
Q: What approach did Leonardo take when asked to paint an angel?

Q: How to best deal with failure?

Q: How does one figure out what their life's task is?

Q: I keep practicing things I’m already good at and avoiding my weak areas. What should I change?
- Finds most relevant chunk, on page 74, as well as another on page 48. Discards other 3 chunks due to irrelevance

Q: When entering a new workplace, what two kinds of things should an apprentice observe?
- Finds the correct chunks, on pages 40-45, as well as page 32

Q: Why did Calatrava study civil engineering after already qualifying in architecture?
- Finds the correct chunks, on pages 79-81

Q: What are the three stages of apprenticeship, and what does each involve?
- Finds the correct chunks, on pages 40-45, and 39 and 32


# Street_Robberies.pdf
Q: What areas tend to have the most street robberies?

Q: How can one avoid being the victim of a street robbery?

Q: How have people preventing being robbed in the streets?

Q: What times do street robberies tend to occur at?

Q: What states in the US allow concealed carry?





# Unanswerable/Irrelevant Questions
Q: What are some challenging upper and lower body calisthenics exercises?

Q: How can I go about creating a reverse-proxy server?

Q: What is a world model and what are its practical applications?

Q: What is software-hardware co-design, specifically for AI systems?

Q: What exact chunk size and overlap does MrBeast recommend for a document-search application?

Q: According to Mastery, what optimizer and learning rate should I use to train a neural network?



# General findings
- Documents that are formatted better seem to have, on average, higher similarity scores for relevant prompts
  - ex. MrBeast document has poor formatting (missing spaces between words) and as a result gets lower similarity scores
    compared to the Mastery document