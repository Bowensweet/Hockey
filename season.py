#TeamSeason class: one hockey team during one season.
class Season:
    #One hockey team during one season.

    def __init__(self, team_name, year, wins, losses, ot_losses,
                 win_pct, goals_for, goals_against):
        self.team_name = team_name
        self.year = year
        self.wins = wins
        self.losses = losses
        self.ot_losses = ot_losses
        self.win_pct = win_pct
        self.goals_for = goals_for
        self.goals_against = goals_against

    def goal_differential(self):
        #Goals scored minus goals allowed.
        return self.goals_for - self.goals_against

    def has_winning_record(self):
        #True if the team won more games than it lost.
        return self.wins > self.losses

    def to_dict(self):
        #Dictionary form of the object, ready for a Pandas DataFrame.
        return {
            "Team Name": self.team_name,
            "Year": self.year,
            "Wins": self.wins,
            "Losses": self.losses,
            "OT Losses": self.ot_losses,
            "Win %": self.win_pct,
            "Goals For": self.goals_for,
            "Goals Against": self.goals_against,
            "Goal Differential": self.goal_differential(),
            "Winning Record": self.has_winning_record(),
        }

    def label(self):
        #Short text description, e.g. 'Boston Bruins (1990)'.
        return f"{self.team_name} ({self.year})"