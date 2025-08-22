# 🎬 Hollywood Network Project

A network analysis and gaming platform for exploring actor collaborations using TMDb data.

## 🎯 Project Features

### ✅ Current Features
- **Six Degrees Game**: Find shortest path between any two actors
- **Network Visualization**: Interactive graphs of actor collaborations  
- **TMDb Data Collection**: Automated actor/movie data gathering
- **Analytics Tools**: Network statistics and insights

### 🔄 In Development
- Web interface with Flask
- Multi-year data expansion
- Advanced game modes
- Predictive analytics

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Get TMDb API Key
1. Sign up at [themoviedb.org](https://www.themoviedb.org/)
2. Go to Settings > API > Create API Key
3. Copy the API Key (shorter one, not the token)
4. Replace `YOUR_API_KEY_HERE` in `src/q1.py`

### 3. Collect Data
```bash
python src/q1.py
```
This creates `data/nodes.csv` and `data/edges.csv`

### 4. Play the Game
```bash
python src/six_degrees_game.py
```

## 📊 Current Network Stats
- **~1,300 actors** from 1999 movies
- **~2,000 connections** based on co-starring
- **Starting point**: Laurence Fishburne network

## 🎮 Game Modes

### Six Degrees of Hollywood
Find the shortest connection between any two actors:

```
🎯 Challenge: Find connection between:
   Tom Hanks ↔ Scarlett Johansson

🎯 Found connection in 2 degrees!
CONNECTION PATH:
🎬 START: Tom Hanks
  ↓ 1:    Robert Downey Jr.
🎯 END:   Scarlett Johansson
```

**Available Modes:**
1. **Search Mode**: Choose specific actors
2. **Random Challenge**: System picks random actor pairs
3. **Network Analysis**: Explore network statistics
4. **Actor Lookup**: Find most connected actors

## 🛠️ Technologies

- **Python 3.8+**: Core language
- **NetworkX**: Graph analysis and algorithms
- **Pandas**: Data manipulation
- **Matplotlib/Plotly**: Visualizations
- **TMDb API**: Real movie/actor data
- **Git**: Version control (local)

## 📁 Project Structure

```
hollywood-network-project/
├── README.md              # This file
├── requirements.txt       # Python dependencies
├── .gitignore            # Git ignore rules
├── src/                  # Source code
│   ├── q1.py            # TMDb data collection
│   ├── six_degrees_game.py  # Main game engine
│   ├── tmdb_visualizer.py   # Network visualization
│   └── web_app/         # Future Flask app
├── data/                # Generated data files
│   ├── nodes.csv        # Actor information
│   ├── edges.csv        # Actor connections
│   └── raw/             # Raw API responses
├── docs/                # Documentation
├── tests/               # Unit tests
└── scripts/             # Utility scripts
```

## 🎯 Development Roadmap

### Phase 1: Core Game ✅
- [x] Data collection from TMDb
- [x] Network analysis tools
- [x] Six Degrees pathfinding
- [x] Interactive command-line game

### Phase 2: Enhanced Features 🔄
- [ ] Web interface with Flask
- [ ] Movie details in connections
- [ ] Multi-year network analysis
- [ ] Actor career timeline

### Phase 3: Advanced Analytics 📈
- [ ] Collaboration prediction
- [ ] Genre-based analysis
- [ ] Network evolution over time
- [ ] Success correlation analysis
