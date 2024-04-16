import 'dart:typed_data';
import 'package:hive/hive.dart';
part 'uint8list_hive_adapter.g.dart';

@HiveType(typeId: 5) // Adjust typeId as needed
class Uint8ListAdapter extends TypeAdapter<Uint8List> {
  @override
  final int typeId = 5; // Adjust typeId as needed

  @override
  void write(BinaryWriter writer, Uint8List obj) {
    writer.writeByteList(obj); // Writing the entire Uint8List
  }

  @override
  Uint8List read(BinaryReader reader) {
    return reader.readByteList(); // Reading the entire Uint8List
  }

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
          other is Uint8ListAdapter && runtimeType == other.runtimeType &&
              typeId == other.typeId;

  @override
  int get hashCode => typeId.hashCode;
}