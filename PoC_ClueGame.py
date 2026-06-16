from dataclasses import dataclass
from enum import Enum


# This is a script for a "proof of concept". 
# It includes deduction tracking, inferenced knowledge based on those deductions, along with a recommendation system.
# A remaining card system was left in progress, it should track remaining cards and if one card of a type is left, infer it belongs in the solution.


class CardType(Enum):
    WEAPON = "WEAPON"
    LOCATION = "LOCATION"
    PERSON = "PERSON"


@dataclass(frozen=True)
class RumorCard:
    idx: int
    name: str
    card_type: CardType

    def __repr__(self):
        return self.name

    @staticmethod
    def from_value(value: str) -> "RumorCard":
        if isinstance(value, RumorCard):
            return value
        if isinstance(value, str):
            for c in rumorDeck:
                if c.name == value:
                    return c
        raise TypeError(f"Cannot find Rumor Card {value}")


@dataclass(frozen=True)
class Player:
    name: str
    numCards: int
    knownCards: list[RumorCard]
    deductionList: list[list[RumorCard]]


@dataclass(frozen=True)
class Rumor:
    creator: str
    weapon: RumorCard
    location: RumorCard
    person: RumorCard
    disprovenBy : str | None
    cardShown: RumorCard | None


rumorDeck : list[RumorCard] = [
    RumorCard(0,"Knife", CardType.WEAPON),RumorCard(1,"Dumbbell", CardType.WEAPON),RumorCard(2,"Rope", CardType.WEAPON),
    RumorCard(3,"Bat", CardType.WEAPON),RumorCard(4,"Poison", CardType.WEAPON),RumorCard(5,"Axe", CardType.WEAPON),
    RumorCard(6,"Chandelier", CardType.WEAPON),RumorCard(7,"Trophy", CardType.WEAPON),RumorCard(8,"Gun", CardType.WEAPON),

    RumorCard(9,"Dinner Room", CardType.LOCATION),RumorCard(10,"Observatory", CardType.LOCATION),RumorCard(11,"Theatre Room", CardType.LOCATION),
    RumorCard(12,"Main Entrance", CardType.LOCATION),RumorCard(13,"Spa", CardType.LOCATION),RumorCard(14,"Kitchen", CardType.LOCATION),
    RumorCard(15,"Guest Room", CardType.LOCATION),RumorCard(16,"Patio", CardType.LOCATION),RumorCard(17,"Living Room", CardType.LOCATION),

    RumorCard(18,"Green", CardType.PERSON),RumorCard(19,"Scarlet", CardType.PERSON),RumorCard(20,"Mustard", CardType.PERSON),
    RumorCard(21,"White", CardType.PERSON),RumorCard(22,"Plum", CardType.PERSON),RumorCard(23,"Peacock", CardType.PERSON)
]


class ClueGame:

    def __init__(self):
        

        self.players : list[Player] = [
            Player("Solution",4,[],[]),
            Player("P1",4,[],[]),Player("P3",4,[],[]),Player("P2",4,[],[]),
            Player("P4",4,[],[]),Player("P5",4,[],[]),Player("P6",4,[],[])
        ]

        self.rumors : list[Rumor] = []
        self.newKnownCardsQueue : list[RumorCard] = []
        self.inferedKnowledgeDebug : list[str] = []

        self.remainingCards : list[list[RumorCard]] = [
            [x for x in rumorDeck if x.card_type == CardType.WEAPON],
            [x for x in rumorDeck if x.card_type == CardType.LOCATION],
            [x for x in rumorDeck if x.card_type == CardType.PERSON]
        ]


    def addKnownCardStr(self,playerName : str, card : str):
        playerValid = False
        for player in self.players:
            if player.name == playerName:
                playerValid = True
                break

        if not playerValid:
            raise Exception(f"Player {playerName} not found")

        rumorCard = RumorCard.from_value(card)
        self.addKnownCard(playerName,rumorCard)



    def addKnownCard(self,playerName : str, card : RumorCard):
        for player in self.players:
            if player.name == playerName:
                player.knownCards.append(card)

                # for remainingCardType in self.remainingCards:
                #     for idx,remainingCard in enumerate(remainingCardType):
                #         if remainingCard.idx == card.idx:
                #             remainingCardType.pop(idx)
                #             break

                self.newKnownCardsQueue.append(card)
                self.inferNewInformationLoop()
                break



    def addRumorStr(self,creator : str, weapon : str, location : str, person : str, disprovenBy : str | None, cardShown : str | None):
        creatorValid = False
        disprovenByValid = False
        if disprovenBy is None:
            disprovenByValid = True
        
        for player in self.players:
            if player.name == creator:
                creatorValid = True
            if disprovenBy is not None and player.name == disprovenBy:
                disprovenByValid = True
        
        if not creatorValid:
            raise Exception(f"Rumor Creator '{creator}' not found in current Player List")
        if not disprovenByValid:
            raise Exception(f"Rumor 'Disproven by' '{disprovenBy}' not found in current Player List")

        weaponCard = RumorCard.from_value(weapon)
        locationCard = RumorCard.from_value(location)
        personCard = RumorCard.from_value(person)

        if weaponCard.card_type is not CardType.WEAPON:
            raise TypeError("Weapon Card parameter received a non-weapon card")
        if locationCard.card_type is not CardType.LOCATION:
            raise TypeError("Location Card parameter received a non-location card")
        if personCard.card_type is not CardType.PERSON:
            raise TypeError("Person Card parameter received a non-person card")

        cardShownCard = None
        if cardShown is not None:
            cardShownCard = RumorCard.from_value(cardShown)
            if cardShownCard.idx != weaponCard.idx and cardShownCard.idx != locationCard.idx and cardShownCard.idx != personCard.idx:
                raise Exception("Shown Card is not equal to one of the cards in the Rumor")

        self.addRumor(Rumor(creator,weaponCard,locationCard,personCard,disprovenBy,cardShownCard))


    def addRumor(self,rumor : Rumor):
        if rumor.disprovenBy is None and rumor.cardShown is not None:
            raise Exception("Logic Error. Rumor was not disproven, but a card was shown")

        self.rumors.append(rumor)
        
        if rumor.disprovenBy is None:
            return
        
        for p in self.players:
            if p.name == rumor.disprovenBy:
                if rumor.cardShown is None:
                    newDeductionList = [rumor.weapon,rumor.location,rumor.person]
                    if not any(x in p.knownCards for x in newDeductionList):
                        p.deductionList.append(newDeductionList)
                        for cardInDeduction in newDeductionList:
                            if any(cardInDeduction in playerKnowledge.knownCards for playerKnowledge in self.players):
                                self.newKnownCardsQueue.append(cardInDeduction)
                else:
                    if not rumor.cardShown in p.knownCards:
                        p.knownCards.append(rumor.cardShown)
                        self.newKnownCardsQueue.append(rumor.cardShown)
                break
        
        if len(self.newKnownCardsQueue) > 0:
            self.inferNewInformationLoop()



    def inferNewInformationLoop(self):
        while len(self.newKnownCardsQueue) > 0:
            cardToRemoveFromDeductions = self.newKnownCardsQueue.pop(0)

            for playerBeingChecked in self.players:
                deductionsToPopIdxs = []
                for idxDeduction,deduction in enumerate(playerBeingChecked.deductionList):
                    for idxCard,singleCard in enumerate(deduction):

                        if singleCard.idx == cardToRemoveFromDeductions.idx:
                            if cardToRemoveFromDeductions not in playerBeingChecked.knownCards:
                                deduction.pop(idxCard)

                                if len(deduction) == 1:
                                    newKnowCard = deduction.pop(0)
                                    deductionsToPopIdxs.append(idxDeduction)
                                    playerBeingChecked.knownCards.append(newKnowCard)
                                    self.newKnownCardsQueue.append(newKnowCard)
                                    self.inferedKnowledgeDebug.append(f"Player {playerBeingChecked.name} was infered to have {newKnowCard}")
                            else:
                                deductionsToPopIdxs.append(idxDeduction)
                
                deductionsToPopIdxs.sort(reverse=True)
                for deductionIdx in deductionsToPopIdxs:
                    playerBeingChecked.deductionList.pop(deductionIdx)

        for remainingCartType in self.remainingCards:
            if len(remainingCartType) == 1:
                lastCardOfType = remainingCartType.pop()
                self.addKnownCardStr("Solution",lastCardOfType)



    def addRumorStr(self,creator : str, weapon : str, location : str, person : str, disprovenBy : str | None, cardShown : str | None):

        creatorValid = False
        disprovenByValid = False
        if disprovenBy is None:
            disprovenByValid = True
        
        for player in self.players:
            if player.name == creator:
                creatorValid = True
            if disprovenBy is not None and player.name == disprovenBy:
                disprovenByValid = True
        
        if not creatorValid:
            raise Exception(f"Rumor Creator '{creator}' not found in current Player List")
        if not disprovenByValid:
            raise Exception(f"Rumor 'Disproven by' '{disprovenBy}' not found in current Player List")

        weaponCard = RumorCard.from_value(weapon)
        locationCard = RumorCard.from_value(location)
        personCard = RumorCard.from_value(person)

        if weaponCard.card_type is not CardType.WEAPON:
            raise TypeError("Weapon Card parameter received a non-weapon card")
        if locationCard.card_type is not CardType.LOCATION:
            raise TypeError("Location Card parameter received a non-location card")
        if personCard.card_type is not CardType.PERSON:
            raise TypeError("Person Card parameter received a non-person card")

        cardShownCard = None
        if cardShown is not None:
            cardShownCard = RumorCard.from_value(cardShown)
            if cardShownCard.idx != weaponCard.idx and cardShownCard.idx != locationCard.idx and cardShownCard.idx != personCard.idx:
                raise Exception("Shown Card is not equal to one of the cards in the Rumor")

        self.addRumor(Rumor(creator,weaponCard,locationCard,personCard,disprovenBy,cardShownCard))


    def addRumor(self,rumor : Rumor):
        if rumor.disprovenBy is None and rumor.cardShown is not None:
            raise Exception("Logic Error. Rumor was not disproven, but a card was shown")

        self.rumors.append(rumor)
        
        if rumor.disprovenBy is None:
            return
        
        for p in self.players:
            if p.name == rumor.disprovenBy:
                if rumor.cardShown is None:
                    newDeductionList = [rumor.weapon,rumor.location,rumor.person]
                    if not any(x in p.knownCards for x in newDeductionList):
                        p.deductionList.append(newDeductionList)
                        for cardInDeduction in newDeductionList:
                            if any(cardInDeduction in playerKnowledge.knownCards for playerKnowledge in self.players):
                                self.newKnownCardsQueue.append(cardInDeduction)
                else:
                    if not rumor.cardShown in p.knownCards:
                        p.knownCards.append(rumor.cardShown)
                        self.newKnownCardsQueue.append(rumor.cardShown)
                break
        
        if len(self.newKnownCardsQueue) > 0:
            self.inferNewInformationLoop()


    def printRecommendation(self):
        recommendationList = {}

        for player in self.players:
            seenPlayerCards = []
            for deduction in player.deductionList:

                extraPoint = 0
                if len(deduction) <= 2:
                    extraPoint = 1

                for card in deduction:
                    if card not in seenPlayerCards:
                        if card not in recommendationList:
                            recommendationList[card] = 0 + extraPoint
                        else:
                            recommendationList[card] += 1 + extraPoint
                        seenPlayerCards.append(card)
                    elif extraPoint == 1 and recommendationList[card] == 0:
                        recommendationList[card] += extraPoint

        recommendationListOrdered = dict(sorted(recommendationList.items(), key=lambda item: item[1], reverse = True))
        print("RECOMMENDED:")
        prevValue = -1
        for key,value in recommendationListOrdered.items():
            
            if value <= 0:
                print("")
                break

            if prevValue != value:
                if prevValue != -1:
                    print("")
                print(f"{value}: {key}",end="")
            else:
                print(f", {key}",end="")
            prevValue = value

            


    def printRemainingCards(self):
        print("REMAINING CARDS:")
        for list in self.remainingCards:
            print(list)

    def printInferedKnowledge(self):
        print("INFERENCES:")
        for inf in self.inferedKnowledgeDebug:
            print(inf)

    def printKnownCards(self):
        print("PLAYERS KNOWN CARDS:")
        for p in self.players:
            print(f"{p.name}: {p.knownCards}")

    def printDeductionListAll(self):  
        print("DEDUCTIONS:")
        for p in self.players:
            print(f"{p.name}:")
            for d in p.deductionList:
                print(d)
            print("\n")

    def printRumors(self):
        for r in self.rumors:
            print(f"Player '{r.creator}' rumored: {r.person}, {r.location}, {r.weapon}. {"Undisproven" if r.disprovenBy is None else "Disproven by '"+str(r.disprovenBy)+"'"}{" with "+str(r.cardShown) if r.cardShown is not None else "" if r.disprovenBy is None else " (Unknown Card)"}")  


clueGame = ClueGame()
clueGame.addKnownCardStr("P1","Poison")
clueGame.addKnownCardStr("P1","Observatory")
clueGame.addKnownCardStr("P1","Spa")
clueGame.addKnownCardStr("P1","Guest Room")

#1st Round
clueGame.addRumorStr("P1","Poison","Theatre Room","White","P2","White") # White ()
clueGame.addRumorStr("P2","Knife","Patio","Plum","P3",None) # Patio
clueGame.addRumorStr("P3","Chandelier","Living Room","Scarlet","P5",None) # Chandelier
clueGame.addRumorStr("P4","Trophy","Kitchen","Mustard",None,None) # MUSTARD!
clueGame.addRumorStr("P5","Bat","Main Entrance","Scarlet","P3",None) # Scarlet
clueGame.addRumorStr("P6","Knife","Kitchen","Plum","P2",None) # Plum

#2nd Round
clueGame.addRumorStr("P1","Knife","Spa","Mustard","P6","Knife") # White, Knife ()
clueGame.addRumorStr("P2","Axe","Guest Room","Mustard","P1","Guest Room") # Patio, Guest Room
clueGame.addRumorStr("P3","Rope","Observatory","Plum","P6",None) # Chandelier, Rope
clueGame.addRumorStr("P4","Gun","Spa","Green","P5",None) # MUSTARD!, Green
clueGame.addRumorStr("P5","Bat","Dinner Room","Peacock","P6",None) # Scarlet, Dinner Room
clueGame.addRumorStr("P6","Rope","Theatre Room","Scarlet","P3",None) # Plum, Scarlet

#3rd Round
clueGame.addRumorStr("P1","Rope","Guest Room","Plum","P2","Plum")  # White, Knife, Plum (Patio, Rope)
clueGame.addRumorStr("P2","Knife","Patio","White","P3",None) # Patio, Guest Room, PATIO?
clueGame.addRumorStr("P3","Gun","Spa","White","P1","Spa") # Chandelier, Rope, Spa
clueGame.addRumorStr("P4","Axe","Dinner Room","Scarlet","P6",None) # MUSTARD!, Green, Dinner Room
clueGame.addRumorStr("P5","Chandelier","Observatory","Green","P1","Observatory") # Scarlet, Dinner Room, Observatory
clueGame.addRumorStr("P6","Dumbbell","Patio","Mustard","P2",None) # Plum, Scarlet, Dumbbell

#4th Round
clueGame.addRumorStr("P1","Dumbbell","Dinner Room","Green","P2","Dumbbell") # White, Knife, Plum, Dumbbell (Patio, Rope)
clueGame.addRumorStr("P2","Poison","Kitchen","Scarlet","P3",None) # Patio, Guest Room, Scarlet
clueGame.addRumorStr("P3","Trophy","Observatory","Peacock","P4",None) # Chandelier, Rope, Spa, Trophy
clueGame.addRumorStr("P4","Bat","Main Entrance","Green","P5",None) # MUSTARD!, Green, Dinner Room, GREEN?
clueGame.addRumorStr("P5","Poison","Spa","Scarlet","P1","Spa") # Scarlet, Dinner Room, Observatory, Spa
clueGame.addRumorStr("P6","Rope","Patio","Scarlet","P3",None) # Plum, Scarlet, Dumbbell, Scarlet

#5th Round
clueGame.addRumorStr("P1","Bat","Main Entrance","Scarlet","P3","Scarlet") # White, Knife, Plum, Dumbbell, Scarlet (Patio, Rope)
clueGame.addRumorStr("P2","Trophy","Spa","Plum","P4",None) # Patio, Guest Room, Scarlet, Trophy
clueGame.addRumorStr("P3","Bat","Patio","Plum","P2",None) # Chandelier, Rope, Spa, Trophy, Plum
clueGame.addRumorStr("P4","Rope","Kitchen","Mustard","P6",None) # MUSTARD!, Green, Dinner Room, Rope
clueGame.addRumorStr("P5","Knife","Guest Room","Peacock","P6",None) # Scarlet, Dinner Room, Observatory, Spa, Knife
clueGame.addRumorStr("P6","Bat","Spa","Green","P1","Spa") # Plum, Scarlet, Dumbbell, Scarlet, Spa

#6th Round
clueGame.addRumorStr("P1","Bat","Dinner Room","Green","P3","Bat") # White, Knife, Plum, Dumbbell, Scarlet, Bat (Patio, Rope, Trophy)
clueGame.addRumorStr("P2","Poison","Spa","Plum","P1","Spa") # Patio, Guest Room, Scarlet, Trophy, Spa
clueGame.addRumorStr("P3","Poison","Dinner Room","White","P6",None) # Chandelier, Rope, Spa, Trophy, Plum, Dinner Room
clueGame.addRumorStr("P4","Trophy","Patio","Plum","P2",None) # MUSTARD!, Green, Dinner Room, Rope, Plum
clueGame.addRumorStr("P5","Chandelier","Living Room","White","P2",None) # Scarlet, Dinner Room, Observatory, Spa, Knife, White
clueGame.addRumorStr("P6","Bat","Living Room","Mustard","P3",None) # Plum, Scarlet, Dumbbell, Scarlet, Spa, Bat

#7th Round
clueGame.addRumorStr("P1","Gun","Main Entrance","Green","P5","Green") # White, Knife, Plum, Dumbbell, Scarlet, Bat, Green (Patio, Rope, Trophy, Dinner Room)
clueGame.addRumorStr("P2","Rope","Spa","White","P6",None) # Patio, Guest Room, Scarlet, Trophy, Spa, Rope
clueGame.addRumorStr("P3","Axe","Patio","Peacock","P2",None) # Chandelier, Rope, Spa, Trophy, Plum, Dinner Room, Axe
clueGame.addRumorStr("P4","Gun","Main Entrance","Mustard","P5",None) # MUSTARD!, Green, Dinner Room, Rope, Plum, Main Entrance
clueGame.addRumorStr("P5","Poison","Kitchen","Peacock","P1","Poison") # Scarlet, Dinner Room, Observatory, Spa, Knife, White, Poison
clueGame.addRumorStr("P6","Bat","Dinner Room","Mustard","P3",None) # Plum, Scarlet, Dumbbell, Scarlet, Spa, Bat, BAT?

#8th Round
clueGame.addRumorStr("P1","Axe","Living Room","Mustard","P2","Axe") # White, Knife, Plum, Dumbbell, Scarlet, Bat, Green, Axe (Patio, Rope, Trophy, Dinner Room)
clueGame.addRumorStr("P2","Gun","Main Entrance","Peacock","P3",None) # Patio, Guest Room, Scarlet, Trophy, Spa, Rope, Peacock
clueGame.addRumorStr("P3","Gun","Kitchen","Peacock","P4",None) # Chandelier, Rope, Spa, Trophy, Plum, Dinner Room, Axe, Kitchen
clueGame.addRumorStr("P4","Poison","Theatre Room","Mustard","P1","Poison") # MUSTARD!, Green, Dinner Room, Rope, Plum, Main Entrance, Poison
clueGame.addRumorStr("P5","Trophy","Patio","Green","P3",None) # Scarlet, Dinner Room, Observatory, Spa, Knife, White, Poison, Patio
clueGame.addRumorStr("P6","Poison","Guest Room","White","P1",None) # Plum, Scarlet, Dumbbell, Scarlet, Spa, Bat, Poison

#9th Round
clueGame.addRumorStr("P1","Gun","Guest Room","Peacock","P3","Peacock") # White, Knife, Plum, Dumbbell, Scarlet, Bat, Green, Axe, Peacock (Patio, Rope, Trophy, Dinner Room)
clueGame.addKnownCardStr("Solution","Mustard")
clueGame.addRumorStr("P2","Poison","Living Room","Plum","P4",None) # Patio, Guest Room, Scarlet, Trophy, Spa, Rope, Peacock, Living Room
clueGame.addRumorStr("P3","Knife","Observatory","Scarlet","P6",None) # Chandelier, Rope, Spa, Trophy, Plum, Dinner Room, Axe, Kitchen, Knife
clueGame.addRumorStr("P4","Chandelier","Patio","Scarlet","P5",None) # MUSTARD!, Green, Dinner Room, Rope, Plum, Main Entrance, Poison, Chandelier
clueGame.addKnownCardStr("Solution","Gun")
clueGame.addKnownCardStr("Solution","Theatre Room")
clueGame.addRumorStr("P5","Dumbbell","Kitchen","Plum","P2",None) # Scarlet, Dinner Room, Observatory, Spa, Knife, White, Poison, Patio, Plum
clueGame.addRumorStr("P6","Knife","Main Entrance","White","P2",None) # Plum, Scarlet, Dumbbell, Scarlet, Spa, Bat, Poison, White

#9th Round
#Win

clueGame.printDeductionListAll()
clueGame.printKnownCards() 
clueGame.printInferedKnowledge()
