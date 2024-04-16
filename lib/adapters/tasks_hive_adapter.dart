import 'package:hive/hive.dart';
part 'tasks_hive_adapter.g.dart';

@HiveType(typeId: 6)
class TaskHive extends HiveObject {
  @HiveField(0)
  int id;

  @HiveField(1)
  String cabecera;

  @HiveField(2)
  String cuerpo;

  @HiveField(3)
  DateTime fechaInicio;

  @HiveField(4)
  DateTime fechaFin;

  @HiveField(5)
  int tipo; // Use the actual enum value (0 for DIARIA, etc.)

  @HiveField(6)
  int estado; // Use the actual enum value (0 for INACTIVO, etc.)

  TaskHive({
    required this.id,
    required this.cabecera,
    required this.cuerpo,
    required this.fechaInicio,
    required this.fechaFin,
    required this.tipo,
    required this.estado,
  });

  factory TaskHive.fromJson(Map<String, dynamic> json) {
    return TaskHive(
      id: json['id'] ?? -1,
      cabecera: json['cabecera'] ?? '',
      cuerpo: json['cuerpo'] ?? '',
      fechaInicio: DateTime.parse(json['fecha_inicio']),
      fechaFin: DateTime.parse(json['fecha_fin']),
      tipo: json['tipo'] ?? 0, // Default to DIARIA
      estado: json['estado'] ?? 0, // Default to INACTIVO
    );
  }
}