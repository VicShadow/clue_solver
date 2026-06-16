// library;


enum RumorCardType {
  weapon,
  location,
  person,
}

sealed class RumorCard {
  final String name;
  const RumorCard({required this.name});
}

class WeaponCard extends RumorCard {
  const WeaponCard({required super.name});
}

class LocationCard extends RumorCard {
  const LocationCard({required super.name});
}

class PersonCard extends RumorCard {
  const PersonCard({required super.name});
}

class Deduction {

}


enum RumorStatus {
  knownCard,
  unkownCard,
  interrupted,
  unanswered,
}

class Rumor {
  final Player creator;
  final WeaponCard weaponCard;
  final LocationCard locationCard;
  final PersonCard personCard;
  final RumorStatus status;
  final Player? disprovenBy;

  Rumor({
    required this.creator,
    required this.weaponCard,
    required this.locationCard,
    required this.personCard,
    required this.status,
    required this.disprovenBy}){
      bool cardWasShowed = status == RumorStatus.knownCard || status == RumorStatus.unkownCard;
      bool existingPlayer = disprovenBy != null;
      if (cardWasShowed != existingPlayer){
        throw ArgumentError('Rumor status/disprovenBy mismatch');
        // throw ArgumentError('A Rumor where a card is showed, either known or unknown, requires the player who showed it. If the rumor was interrupted or unanswered, the player must be null');
      }
    }

}



class Player {
  final String name;
  List<RumorCard> knownCards = List.empty();
  List<Deduction> deductions = List.empty();

  Player({required this.name});
}


void main(List<String> args) { //Test stuff
  Rumor test = Rumor(
    creator: Player(name: "Vic"),
    weaponCard: WeaponCard(name: "Gun"),
    locationCard: LocationCard(name: "Kitchen"),
    personCard: PersonCard(name: "White"),
    status: RumorStatus.knownCard,
    disprovenBy: null);

  print(test);
}