import stdio
from instream import InStream

LABELS = ["batting", "baserunning", "fielding", "power", "contact"]
DIRECTION = [1, 1, 1, 1, -1]  # -1 because fewer strikeouts is better
N = len(LABELS)

def mean(values):
    total = 0.0
    for value in values:
        total += value
    return total / len(values)

def stddev(values):
    average = mean(values)
    total = 0.0
    for value in values:
        total += (value - average) ** 2
    return (total / (len(values) - 1)) ** 0.5

# Rough playoff chance: 88 wins is about 50/50
def playoffChance(wins):
    return 1 / (1 + 2 ** ((88 - wins) / 3))

# Standardize each column so that positive always means good
def standardize(rows):
    columns = []
    for j in range(N):
        values = []
        for row in rows:
            values += [row[j]]
        average = mean(values)
        deviation = stddev(values)
        column = []
        for value in values:
            column += [DIRECTION[j] * (value - average) / deviation]
        columns += [column]
    return columns

# Insertion sort by the first item in each row, largest first
def sortRows(rows):
    for a in range(1, len(rows)):
        b = a
        while b > 0 and rows[b][0] > rows[b - 1][0]:
            rows[b], rows[b - 1] = rows[b - 1], rows[b]
            b -= 1

# Read the players
names = []
positions = []
stats = []
wars = []
while not stdio.isEmpty():
    names += [stdio.readString()]
    positions += [stdio.readString()]
    stdio.readString()  # bats
    stdio.readString()  # throws
    row = []
    for j in range(N):
        row += [stdio.readFloat()]
    stats += [row]
    stdio.readInt()  # age
    wars += [stdio.readFloat()]

# Read the teams
teamFile = InStream("teams.txt")
teamNames = []
needs = []
teamStats = []
wins = []
while not teamFile.isEmpty():
    teamNames += [teamFile.readString()]
    needs += [teamFile.readString().split(",")]
    row = []
    for j in range(N):
        row += [teamFile.readFloat()]
    teamStats += [row]
    wins += [teamFile.readInt()]

playerZ = standardize(stats)
teamZ = standardize(teamStats)

# A DH doesn't field, so treat his fielding as neutral
for i in range(len(names)):
    if positions[i] == "DH":
        playerZ[2][i] = 0.0

for i in range(len(names)):
    stdio.writeln("\n" + names[i] + " (" + positions[i] + ")")
    matches = []  # [fit, team, reasons, boost, hurts]

    for t in range(len(teamNames)):
        if positions[i] in needs[t] or "ANY" in needs[t]:
            score = 0.0
            total = 0.0
            helps = ""
            hurts = ""
            for j in range(N):
                value = playerZ[j][i]
                weight = 1.0
                if teamZ[j][t] < -0.5:  # team is weak here
                    weight = 1.0 - teamZ[j][t]
                    if value > 0.5:
                        helps += " " + LABELS[j]
                total += weight
                if teamZ[j][t] < -0.5 and value < 0:
                    weight *= 2  # adds to an existing problem
                    hurts += " " + LABELS[j]
                score += weight * value
            reasons = "helps:" + helps + " | hurts:" + hurts
            boost = (playoffChance(wins[t] + wars[i])
                     - playoffChance(wins[t]))
            matches += [[score / total, teamNames[t], reasons,
                         boost, hurts]]

    if len(matches) == 0:
        stdio.writeln("  No team in the file needs this position")
        continue

    sortRows(matches)
    stdio.writeln("  Best stat fits:")
    for match in matches[:3]:
        stdio.writef("    %s %.2f (%s)\n", match[1], match[0], match[2])

    # Should sign: adds to no weakness, ranked by playoff boost
    should = []
    for match in matches:
        if match[4] == "" and match[3] > 0:
            should += [[match[3], match[1]]]
    sortRows(should)
    stdio.writeln("  Biggest contender boost:")
    for pick in should[:3]:
        stdio.writef("    %s +%.1f points\n", pick[1], 100 * pick[0])
    if len(should) == 0:
        stdio.writeln("    none that help without a downside")