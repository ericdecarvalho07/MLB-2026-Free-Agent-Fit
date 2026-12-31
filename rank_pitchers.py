import sys
import stdio
from instream import InStream

LABELS = ["run-prevention", "strikeouts", "control", "home-runs"]
DIRECTION = [-1, 1, -1, -1]  # -1 means lower is better
N = len(LABELS)
ROLE = sys.argv[1]  # SP or RP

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

def playoffChance(wins):
    return 1 / (1 + 2 ** ((88 - wins) / 3))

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

def sortRows(rows):
    for a in range(1, len(rows)):
        b = a
        while b > 0 and rows[b][0] > rows[b - 1][0]:
            rows[b], rows[b - 1] = rows[b - 1], rows[b]
            b -= 1

names = []
stats = []
wars = []
while not stdio.isEmpty():
    names += [stdio.readString()]
    stdio.readString()  # throws
    row = []
    for j in range(N):
        row += [stdio.readFloat()]
    stats += [row]
    stdio.readInt()  # age
    wars += [stdio.readFloat()]

teamFile = InStream("pitching_teams.txt")
teamNames = []
needs = []
teamStats = []
wins = []
while not teamFile.isEmpty():
    teamNames += [teamFile.readString()]
    needs += [teamFile.readString().split(",")]
    numbers = []
    for j in range(2 * N):
        numbers += [teamFile.readFloat()]
    if ROLE == "SP":
        teamStats += [numbers[:N]]  # rotation
    else:
        teamStats += [numbers[N:]]  # bullpen
    wins += [teamFile.readInt()]

playerZ = standardize(stats)
teamZ = standardize(teamStats)

for i in range(len(names)):
    stdio.writeln("\n" + names[i] + " (" + ROLE + ")")
    matches = []  # [fit, team, reasons, boost, hurts]
    for t in range(len(teamNames)):
        if ROLE in needs[t]:
            score = 0.0
            total = 0.0
            helps = ""
            hurts = ""
            for j in range(N):
                value = playerZ[j][i]
                weight = 1.0
                if teamZ[j][t] < -0.5:
                    weight = 1.0 - teamZ[j][t]
                    if value > 0.5:
                        helps += " " + LABELS[j]
                total += weight
                if teamZ[j][t] < -0.5 and value < 0:
                    weight *= 2
                    hurts += " " + LABELS[j]
                score += weight * value
            reasons = "helps:" + helps + " | hurts:" + hurts
            boost = (playoffChance(wins[t] + wars[i])
                     - playoffChance(wins[t]))
            matches += [[score / total, teamNames[t], reasons,
                         boost, hurts]]

    sortRows(matches)
    stdio.writeln("  Best stat fits:")
    for match in matches[:3]:
        stdio.writef("    %s %.2f (%s)\n", match[1], match[0], match[2])

    should = []
    for match in matches:
        if match[4] == "" and match[3] > 0:
            should += [[match[3], match[1]]]
    sortRows(should)
    stdio.writeln("  Biggest contender boost:")
    for pick in should[:3]:
        stdio.writef("    %s +%.1f points\n", pick[1], 100 * pick[0])