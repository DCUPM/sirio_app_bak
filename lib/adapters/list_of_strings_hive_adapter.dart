import 'package:hive/hive.dart';
part 'list_of_strings_hive_adapter.g.dart';

@HiveType(typeId: 4) // Adjust typeId as needed
class ListStringAdapter extends TypeAdapter<List<String>> {
  @override
  final int typeId = 4; // Adjust typeId as needed

  @override
  void write(BinaryWriter writer, List<String> obj) {
    writer.writeByte(obj.length); // Writing the length as a byte
    for (final item in obj) {
      writer.writeString(item); // Writing each string
    }
  }

  @override
  List<String> read(BinaryReader reader) {
    final length = reader.readByte(); // Reading the length
    final list = <String>[];
    for (int i = 0; i < length; i++) {
      list.add(reader.readString()); // Reading each string
    }
    return list;
  }

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
          other is ListStringAdapter && runtimeType == other.runtimeType &&
              typeId == other.typeId;

  @override
  int get hashCode => typeId.hashCode;
}