import http.client
import json
import csv
import time


#############################################################################################################################
# cse6242
# All instructions, code comments, etc. contained within this notebook are part of the assignment instructions.
# Portions of this file will auto-graded in Gradescope using different sets of parameters / data to ensure that values are not
# hard-coded.
#
# Instructions:  Implement all methods in this file that have a return
# value of 'NotImplemented'. See the documentation within each method for specific details, including
# the expected return value
#
# Helper Functions:
# You are permitted to write additional helper functions/methods or use additional instance variables within
# the `Graph` class or `TMDbAPIUtils` class so long as the originally included methods work as required.
#
# Use:
# The `Graph` class  is used to represent and store the data for the TMDb co-actor network graph.  This class must
# also provide some basic analytics, i.e., number of nodes, edges, and nodes with the highest degree.
#
# The `TMDbAPIUtils` class is used to retrieve Actor/Movie data using themoviedb.org API.  We have provided a few necessary methods
# to test your code w/ the API, e.g.: get_movie_cast(), get_movie_credits_for_person().  You may add additional
# methods and instance variables as desired (see Helper Functions).
#
# The data that you retrieve from the TMDb API is used to build your graph using the Graph class.  After you build your graph using the
# TMDb API data, use the Graph class write_edges_file & write_nodes_file methods to produce the separate nodes and edges
# .csv files for submission to Gradescope.
#
# While building the co-actor graph, you will be required to write code to expand the graph by iterating
# through a portion of the graph nodes and finding similar artists using the TMDb API. We will not grade this code directly
# but will grade the resulting graph data in your nodes and edges .csv files.
#
#############################################################################################################################


class Graph:

    # Do not modify
    def __init__(self, with_nodes_file=None, with_edges_file=None):
        """
        option 1:  init as an empty graph and add nodes
        option 2: init by specifying a path to nodes & edges files
        """
        self.nodes = []
        self.edges = []
        if with_nodes_file and with_edges_file:
            nodes_CSV = csv.reader(open(with_nodes_file))
            nodes_CSV = list(nodes_CSV)[1:]
            self.nodes = [(n[0], n[1]) for n in nodes_CSV]

            edges_CSV = csv.reader(open(with_edges_file))
            edges_CSV = list(edges_CSV)[1:]
            self.edges = [(e[0], e[1]) for e in edges_CSV]


    def add_node(self, id: str, name: str) -> None:
        """
        add a tuple (id, name) representing a node to self.nodes if it does not already exist
        The graph should not contain any duplicate nodes
        """
        # Remove commas from name as specified in instructions
        clean_name = name.replace(',', '')
        node = (id, clean_name)

        # Check if node already exists (by id)
        for existing_node in self.nodes:
            if existing_node[0] == id:
                return

        # Add node if it doesn't exist
        self.nodes.append(node)


    def add_edge(self, source: str, target: str) -> None:
        """
        Add an edge between two nodes if it does not already exist.
        An edge is represented by a tuple containing two strings: e.g.: ('source', 'target').
        Where 'source' is the id of the source node and 'target' is the id of the target node
        e.g., for two nodes with ids 'a' and 'b' respectively, add the tuple ('a', 'b') to self.edges
        """
        # Since this is an undirected graph, we need to avoid duplicate edges
        # Store edges in a consistent order to prevent (a,b) and (b,a) duplicates
        edge1 = (source, target)
        edge2 = (target, source)

        # Check if edge already exists in either direction
        if edge1 not in self.edges and edge2 not in self.edges:
            self.edges.append(edge1)


    def total_nodes(self) -> int:
        """
        Returns an integer value for the total number of nodes in the graph
        """
        return len(self.nodes)


    def total_edges(self) -> int:
        """
        Returns an integer value for the total number of edges in the graph
        """
        return len(self.edges)


    def max_degree_nodes(self) -> dict:
        """
        Return the node(s) with the highest degree
        Return multiple nodes in the event of a tie
        Format is a dict where the key is the node_id and the value is an integer for the node degree
        e.g. {'a': 8}
        or {'a': 22, 'b': 22}
        """
        # Calculate degree for each node
        degrees = {}

        # Initialize all nodes with degree 0
        for node in self.nodes:
            degrees[node[0]] = 0

        # Count edges for each node
        for edge in self.edges:
            source, target = edge
            if source in degrees:
                degrees[source] += 1
            if target in degrees:
                degrees[target] += 1

        # Find maximum degree
        if not degrees:
            return {}

        max_degree = max(degrees.values())

        # Return all nodes with maximum degree
        max_nodes = {node_id: degree for node_id, degree in degrees.items() if degree == max_degree}
        return max_nodes


    def print_nodes(self):
        """
        No further implementation required
        May be used for de-bugging if necessary
        """
        print(self.nodes)


    def print_edges(self):
        """
        No further implementation required
        May be used for de-bugging if necessary
        """
        print(self.edges)


    # Do not modify
    def write_edges_file(self, path="edges.csv")->None:
        """
        write all edges out as .csv
        :param path: string
        :return: None
        """
        edges_path = path
        edges_file = open(edges_path, 'w', encoding='utf-8')

        edges_file.write("source" + "," + "target" + "\n")

        for e in self.edges:
            edges_file.write(e[0] + "," + e[1] + "\n")

        edges_file.close()
        print("finished writing edges to csv")


    # Do not modify
    def write_nodes_file(self, path="nodes.csv")->None:
        """
        write all nodes out as .csv
        :param path: string
        :return: None
        """
        nodes_path = path
        nodes_file = open(nodes_path, 'w', encoding='utf-8')

        nodes_file.write("id,name" + "\n")
        for n in self.nodes:
            nodes_file.write(n[0] + "," + n[1] + "\n")
        nodes_file.close()
        print("finished writing nodes to csv")



class  TMDBAPIUtils:

    # Do not modify
    def __init__(self, api_key:str):
        self.api_key=api_key


    def get_movie_cast(self, movie_id:str, limit:int=None, exclude_ids:list[int]=None) -> list:
        """
        Get the movie cast for a given movie id, with optional parameters to exclude an cast member
        from being returned and/or to limit the number of returned cast members
        documentation url: https://developers.themoviedb.org/3/movies/get-movie-credits

        :param string movie_id: a movie_id
        :param list exclude_ids: a list of ints containing ids (not cast_ids) of cast members  that should be excluded from the returned result
            e.g., if exclude_ids are [353, 455] then exclude these from any result.
        :param integer limit: maximum number of returned cast members by their 'order' attribute
            e.g., limit=5 will attempt to return the 5 cast members having 'order' attribute values between 0-4
            If after excluding, there are fewer cast members than the specified limit, then return the remaining members (excluding the ones whose order values are outside the limit range).
            If cast members with 'order' attribute in the specified limit range have been excluded, do not include more cast members to reach the limit.
            If after excluding, the limit is not specified, then return all remaining cast members."
            e.g., if limit=5 and the actor whose id corresponds to cast member with order=1 is to be excluded,
            return cast members with order values [0, 2, 3, 4], not [0, 2, 3, 4, 5]
        :rtype: list
            return a list of dicts, one dict per cast member with the following structure:
                [{'id': '97909' # the id of the cast member
                'character': 'John Doe' # the name of the character played
                'credit_id': '52fe4249c3a36847f8012927' # id of the credit, ...}, ... ]
                Note that this is an example of the structure of the list and some of the fields returned by the API.
                The result of the API call will include many more fields for each cast member.
        """
        try:
            # Setup connection to TMDb API
            conn = http.client.HTTPSConnection("api.themoviedb.org")

            # Make API request
            url = f"/3/movie/{movie_id}/credits?api_key={self.api_key}&language=en-US"
            conn.request("GET", url)
            response = conn.getresponse()

            if response.status != 200:
                conn.close()
                return []

            data = json.loads(response.read().decode())
            conn.close()

            # Get cast from response
            cast = data.get('cast', [])

            # Filter and process cast members
            result = []

            for cast_member in cast:
                cast_id = cast_member.get('id')
                order = cast_member.get('order', 999)  # Default high order if missing

                # Apply limit filter first (order must be within limit range)
                if limit is not None and order >= limit:
                    continue

                # Apply exclude_ids filter
                if exclude_ids and cast_id in exclude_ids:
                    continue

                result.append(cast_member)

            # Sort by order to ensure consistency
            result.sort(key=lambda x: x.get('order', 999))

            return result

        except Exception as e:
            print(f"Error getting movie cast for {movie_id}: {e}")
            return []


    def get_movie_credits_for_person(self, person_id: str, start_date: str = None, end_date: str = None) -> list:
        """
        Using the TMDb API, get the movie credits for a person serving in a cast role
        documentation url: https://developers.themoviedb.org/3/people/get-person-movie-credits

        :param string person_id: the id of a person
        :param start_date: optional parameter to return the movie credit if the release date >= the specified date
            dates should be formatted like 'YYYY-MM-DD'
            e.g., if the start_date is '2024-01-01', then only return credits with a release_date on or after '2024-01-01'
        :param end_date: optional parameter to return the movie credit if the release date <= the specified date
            dates should be formatted like 'YYYY-MM-DD'
            e.g., if the end_date is '2024-01-01', then only return credits with a release_date on or before '2024-01-01'
        :rtype: list
            return a list of dicts, one dict per movie credit with the following structure:
                [{'id': '97909' # the id of the movie credit
                'title': 'Long, Stock and Two Smoking Barrels' # the title (not original title) of the credit
                'release_date': '2024-01-01' # the string value of the release_date value for the credit}, ... ]

        IMPORTANT: You should format your dates like 'YYYY-MM-DD' e.g. '2024-01-29'.  You can assume the API will
            format them in the same way. You can compare these as strings without doing any conversion.
        """
        try:
            # Setup connection to TMDb API
            conn = http.client.HTTPSConnection("api.themoviedb.org")

            # Make API request
            url = f"/3/person/{person_id}/movie_credits?api_key={self.api_key}&language=en-US"
            conn.request("GET", url)
            response = conn.getresponse()

            if response.status != 200:
                conn.close()
                return []

            data = json.loads(response.read().decode())
            conn.close()

            # Get cast credits (not crew)
            cast_credits = data.get('cast', [])

            result = []

            for credit in cast_credits:
                movie_id = credit.get('id')
                title = credit.get('title')
                release_date = credit.get('release_date')

                # Skip if essential data is missing - but allow empty release_date
                if not movie_id or not title:
                    continue

                # Apply date filters if specified and release_date exists
                if start_date and release_date:
                    if release_date < start_date:
                        continue

                if end_date and release_date:
                    if release_date > end_date:
                        continue

                # Include credits even with empty/null release_date when no date filters
                # or when date filters don't exclude them
                result.append({
                    'id': str(movie_id),
                    'title': title,
                    'release_date': release_date if release_date else ''
                })

            return result

        except Exception as e:
            print(f"Error getting movie credits for person {person_id}: {e}")
            return []


#############################################################################################################################
#
# BUILDING YOUR GRAPH
#
# Working with the API:  See use of http.request: https://docs.python.org/3/library/http.client.html#examples
#
# Using TMDb's API, build a co-actor network for the actor's/actress' movies released in 1999.
# In this graph, each node represents an actor
# An edge between any two nodes indicates that the two actors/actresses acted in a movie together in 1999.
# i.e., they share a movie credit.
# e.g., An edge between Samuel L. Jackson and Robert Downey Jr. indicates that they have acted in one
# or more movies together in 1999.
#
# For this assignment, we are interested in a co-actor network of movies in 1999; specifically,
# we only want the first 5 co-actors in each movie credit with a release date in 1999.
# Build your co-actor graph on the actor 'Laurence Fishburne' w/ person_id 2975.
#
# You will need to add extra functions or code to accomplish this.  We will not directly call or explicitly grade your
# algorithm. We will instead measure the correctness of your output by evaluating the data in your nodes.csv and edges.csv files.
#
# GRAPH SIZE
# Since the TMDB API is a live database, the number of nodes / edges in the final graph will vary slightly depending on when
# you execute your graph building code. We take this into account by rebuilding the solution graph every few days and
# updating the auto-grader.  We compare your graph to our solution with a margin of +/- 200 for nodes and +/- 300 for edges.
#
# e.g., if the current solution contains 507 nodes then the min/max range is 307-707.
# The same method is used to calculate the edges with the exception of using the aforementioned edge margin.
# ----------------------------------------------------------------------------------------------------------------------
# BEGIN BUILD CO-ACTOR NETWORK
#
# INITIALIZE GRAPH
#   Initialize a Graph object with a single node representing Laurence Fishburne
#
# BEGIN BUILD BASE GRAPH:
#   Find all of Laurence Fishburne's movie credits that have a release date in 1999.
#   FOR each movie credit:
#   |   get the movie cast members having an 'order' value between 0-4 (these are the co-actors)
#   |
#   |   FOR each movie cast member:
#   |   |   using graph.add_node(), add the movie cast member as a node (keep track of all new nodes added to the graph)
#   |   |   using graph.add_edge(), add an edge between the Laurence Fishburne (actor) node
#   |   |   and each new node (co-actor/co-actress)
#   |   END FOR
#   END FOR
# END BUILD BASE GRAPH
#
#
# BEGIN LOOP - DO 2 TIMES:
#   IF first iteration of loop:
#   |   nodes = The nodes added in the BUILD BASE GRAPH (this excludes the original node of Laurence Fishburne!)
#   ELSE
#   |    nodes = The nodes added in the previous iteration:
#   ENDIF
#
#   FOR each node in nodes:
#   |  get the movie credits for the actor that have a release date in 1999.
#   |
#   |   FOR each movie credit:
#   |   |   try to get the 5 movie cast members having an 'order' value between 0-4
#   |   |
#   |   |   FOR each movie cast member:
#   |   |   |   IF the node doesn't already exist:
#   |   |   |   |    add the node to the graph (track all new nodes added to the graph)
#   |   |   |   ENDIF
#   |   |   |
#   |   |   |   IF the edge does not exist:
#   |   |   |   |   add an edge between the node (actor) and the new node (co-actor/co-actress)
#   |   |   |   ENDIF
#   |   |   END FOR
#   |   END FOR
#   END FOR
# END LOOP
#
# Your graph should not have any duplicate edges or nodes
# Write out your finished graph as a nodes file and an edges file using:
#   graph.write_edges_file()
#   graph.write_nodes_file()
#
# END BUILD CO-ACTOR NETWORK
# ----------------------------------------------------------------------------------------------------------------------

# Exception handling and best practices
# - You should use the param 'language=en-US' in all API calls to avoid encoding issues when writing data to file.
# - If the actor name has a comma char ',' it should be removed to prevent extra columns from being inserted into the .csv file
# - Some movie_credits do not return cast data. Handle this situation by skipping these instances.
# - While The TMDb API does not have a rate-limiting scheme in place, consider that making hundreds / thousands of calls
#   can occasionally result in timeout errors. If you continue to experience 'ConnectionRefusedError : [Errno 61] Connection refused',
#   - wait a while and then try again.  It may be necessary to insert periodic sleeps when you are building your graph.


def return_name()->str:
    """
    Return a string containing your GT Username
    e.g., gburdell3
    Do not return your 9 digit GTId
    """
    return "tbakther3"  # Replace with your actual GT username


def build_graph(tmdb_api_utils, graph):
    """
    Build the co-actor network following the specified algorithm
    """
    print("Starting graph building process...")

    # INITIALIZE: Laurence Fishburne is already added
    laurence_id = '2975'

    # BUILD BASE GRAPH
    print("Building base graph...")
    print("Getting Laurence Fishburne's 1999 movie credits...")

    # Get Laurence Fishburne's 1999 movie credits
    laurence_credits = tmdb_api_utils.get_movie_credits_for_person(
        laurence_id, start_date='1999-01-01', end_date='1999-12-31'
    )

    print(f"Found {len(laurence_credits)} movies for Laurence Fishburne in 1999")

    # Track newly added nodes for each iteration
    base_graph_new_nodes = []

    # Process each movie
    for credit in laurence_credits:
        movie_id = credit['id']
        movie_title = credit['title']
        print(f"Processing movie: {movie_title} (ID: {movie_id})")

        # Get cast for this movie (limit to 5, order 0-4)
        cast = tmdb_api_utils.get_movie_cast(movie_id, limit=5)

        if not cast:
            print(f"  No cast data for {movie_title}")
            continue

        print(f"  Found {len(cast)} cast members")

        # Add each cast member as node and edge to Laurence
        for cast_member in cast:
            actor_id = str(cast_member.get('id'))
            actor_name = cast_member.get('name', '')

            if actor_id == laurence_id:  # Skip Laurence himself
                continue

            # Add node if new
            initial_node_count = graph.total_nodes()
            graph.add_node(actor_id, actor_name)

            if graph.total_nodes() > initial_node_count:  # New node was added
                base_graph_new_nodes.append(actor_id)
                print(f"    Added new node: {actor_name} (ID: {actor_id})")

            # Add edge between Laurence and this actor
            graph.add_edge(laurence_id, actor_id)

        # Add small delay to avoid overwhelming the API
        time.sleep(0.1)

    print(f"Base graph complete. Added {len(base_graph_new_nodes)} new nodes")
    print(f"Current graph size: {graph.total_nodes()} nodes, {graph.total_edges()} edges")

    # BEGIN LOOP - DO 2 TIMES
    current_new_nodes = base_graph_new_nodes

    for iteration in range(2):
        print(f"\nStarting iteration {iteration + 1}/2...")
        print(f"Processing {len(current_new_nodes)} nodes from previous iteration")

        next_iteration_new_nodes = []

        # FOR each node in current_new_nodes
        for node_id in current_new_nodes:
            # Find the node name for logging
            node_name = "Unknown"
            for node in graph.nodes:
                if node[0] == node_id:
                    node_name = node[1]
                    break

            print(f"  Processing actor: {node_name} (ID: {node_id})")

            # Get movie credits for this actor in 1999
            actor_credits = tmdb_api_utils.get_movie_credits_for_person(
                node_id, start_date='1999-01-01', end_date='1999-12-31'
            )

            print(f"    Found {len(actor_credits)} movies in 1999")

            # FOR each movie credit
            for credit in actor_credits:
                movie_id = credit['id']

                # Get cast for this movie (limit to 5, order 0-4)
                cast = tmdb_api_utils.get_movie_cast(movie_id, limit=5)

                if not cast:
                    continue

                # FOR each movie cast member
                for cast_member in cast:
                    coactor_id = str(cast_member.get('id'))
                    coactor_name = cast_member.get('name', '')

                    # Add node if it doesn't exist
                    initial_node_count = graph.total_nodes()
                    graph.add_node(coactor_id, coactor_name)

                    if graph.total_nodes() > initial_node_count:  # New node was added
                        next_iteration_new_nodes.append(coactor_id)

                    # Add edge if it doesn't exist
                    graph.add_edge(node_id, coactor_id)

            # Add small delay
            time.sleep(0.1)

        current_new_nodes = next_iteration_new_nodes
        print(f"Iteration {iteration + 1} complete. Added {len(next_iteration_new_nodes)} new nodes")
        print(f"Current graph size: {graph.total_nodes()} nodes, {graph.total_edges()} edges")

    print("Graph building complete!")
    print(f"Final graph size: {graph.total_nodes()} nodes, {graph.total_edges()} edges")


# You should modify __main__ as you see fit to build/test your graph using  the TMDBAPIUtils & Graph classes.
# Some boilerplate/sample code is provided for demonstration. We will not call __main__ during grading.

if __name__ == "__main__":

    graph = Graph()
    graph.add_node(id='2975', name='Laurence Fishburne')

    # Replace with your actual API key
    api_key = '79c4dd61d14ca96d70575bcd068c481f'  # Make sure to replace this with your actual API key

    if api_key == 'YOUR_API_KEY_HERE':
        print("Please replace 'YOUR_API_KEY_HERE' with your actual TMDb API key!")
        print("Get your API key from https://www.themoviedb.org/settings/api")
        exit(1)

    tmdb_api_utils = TMDBAPIUtils(api_key=api_key)

    # Build the co-actor graph following the specified algorithm
    build_graph(tmdb_api_utils, graph)

    # Write output files
    graph.write_edges_file()
    graph.write_nodes_file()

    # Display some statistics
    print(f"\nGraph Statistics:")
    print(f"Total nodes: {graph.total_nodes()}")
    print(f"Total edges: {graph.total_edges()}")

    max_degree_nodes = graph.max_degree_nodes()
    print(f"Nodes with highest degree: {max_degree_nodes}")

    # If you have already built & written out your graph, you could read in your nodes & edges files
    # to perform testing on your graph.
    # graph = Graph(with_edges_file="edges.csv", with_nodes_file="nodes.csv")
