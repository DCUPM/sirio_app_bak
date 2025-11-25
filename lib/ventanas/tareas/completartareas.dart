// dart
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../../constants/constants.dart' as cst;
import '../../api/hivebox/hive_box_api.dart' as hb;

class CompletarTareasScreen extends StatefulWidget {
  @override
  _CompletarTareasScreenState createState() => _CompletarTareasScreenState();
}

class _CompletarTareasScreenState extends State<CompletarTareasScreen> {
  List<dynamic> normalTasks = [];
  bool isLoading = true;

  // Controller se convierte en campo del State para controlar su ciclo de vida
  TextEditingController? _rejectReasonController;

  @override
  void initState() {
    super.initState();
    fetchTasks();
  }

  @override
  void dispose() {
    _rejectReasonController?.dispose();
    super.dispose();
  }

  Future<void> fetchTasks() async {
    try {
      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }
      final url = Uri.parse(
          '${cst.uriTasksList}?show_profile=true&state=delivered');
      final response = await http.get(
          url, headers: {cst.authHeader: '${cst.authTokenType} $token'});
      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        if (!mounted) return;
        setState(() {
          normalTasks = data['normal_tasks'];
          isLoading = false;
        });
      } else {
        throw Exception('Error al obtener las tareas');
      }
    } catch (e) {
      if (!mounted) return;
      setState(() {
        isLoading = false;
      });
      print(e);
    }
  }

  Future<bool> _completeOrRejectTask(int taskId, int userId, {String? rejectionReason}) async {
    try {
      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }

      final url = Uri.parse(cst.uriCompleteTask);
      final body = {
        "task_id": taskId,
        "user_id": userId,
        if (rejectionReason != null && rejectionReason.trim().isNotEmpty)
          "rejection_reason": rejectionReason.trim(),
      };

      final response = await http.post(
        url,
        headers: {
          cst.authHeader: '${cst.authTokenType} $token',
          'Content-Type': 'application/json',
        },
        body: json.encode(body),
      );

      if (response.statusCode >= 200 && response.statusCode < 300) {
        return true;
      } else {
        print('Error API complete/reject: ${response.statusCode} ${response.body}');
        return false;
      }
    } catch (e) {
      print(e);
      return false;
    }
  }

  // Retorna true si se envió el rechazo correctamente, false si fallo, null si se cerró sin enviar
  Future<bool?> _showRejectReasonDialog(BuildContext parentContext, int taskId, int userId) async {
    // Usar el controller del State; crear si no existe
    _rejectReasonController ??= TextEditingController();
    String? errorText;
    final controller = _rejectReasonController!;

    final result = await showDialog<bool>(
      context: parentContext,
      useRootNavigator: true,
      builder: (dialogContext) {
        return StatefulBuilder(
          builder: (contextSB, setState) {
            return AlertDialog(
              title: Text(
                'Introduce los motivos de rechazo',
                textAlign: TextAlign.center,
                style: TextStyle(
                  fontFamily: 'Poppins',
                  fontWeight: FontWeight.bold,
                  color: Color(0xff2d3f69),
                ),
              ),
              content: SingleChildScrollView(
                child: ConstrainedBox(
                  constraints: BoxConstraints(
                    maxHeight: MediaQuery.of(dialogContext).size.height * 0.45,
                  ),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      TextField(
                        controller: controller,
                        autofocus: true,
                        keyboardType: TextInputType.multiline,
                        maxLines: 4,
                        decoration: InputDecoration(
                          hintText: 'Escribe el motivo...',
                          hintStyle: TextStyle(fontFamily: 'Poppins'),
                          errorText: errorText,
                          border: OutlineInputBorder(),
                        ),
                        style: TextStyle(fontFamily: 'Poppins'),
                      ),
                    ],
                  ),
                ),
              ),
              actionsPadding: const EdgeInsets.symmetric(horizontal: 12.0, vertical: 8.0),
              actions: [
                TextButton(
                  onPressed: () {
                    Navigator.of(dialogContext, rootNavigator: true).pop(null);
                  },
                  child: Text(
                    'Cerrar',
                    style: TextStyle(
                      fontFamily: 'Poppins',
                      color: Colors.grey[700],
                    ),
                  ),
                ),
                ElevatedButton(
                  onPressed: () async {
                    if (controller.text.trim().isEmpty) {
                      setState(() {
                        errorText = 'Es obligatorio rellenar el motivo';
                      });
                      return;
                    }

                    final success = await _completeOrRejectTask(
                      taskId,
                      userId,
                      rejectionReason: controller.text,
                    );

                    Navigator.of(dialogContext, rootNavigator: true).pop(success);
                  },
                  style: ElevatedButton.styleFrom(
                    backgroundColor: const Color(0xff2d3f69),
                  ),
                  child: Text(
                    'Enviar',
                    style: TextStyle(
                      fontFamily: 'Poppins',
                      color: Colors.white,
                    ),
                  ),
                ),
              ],
            );
          },
        );
      },
    );

    // Después de await, limpiar el texto (no se dispone aquí; se dispone en dispose del State)
    if (!mounted) return result;
    if (result == true) {
      ScaffoldMessenger.of(parentContext).showSnackBar(
        SnackBar(content: Text('Rechazo enviado correctamente')),
      );
    } else if (result == false) {
      ScaffoldMessenger.of(parentContext).showSnackBar(
        SnackBar(content: Text('Error al enviar el rechazo')),
      );
    }

    // Limpiar contenido para la próxima apertura
    controller.clear();
    return result;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Completar Tareas',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
        centerTitle: true,
        backgroundColor: const Color(0xff2d3f69),
        iconTheme: IconThemeData(
          color: Colors.white,
        ),
      ),
      body: isLoading
          ? Center(child: CircularProgressIndicator())
          : Column(
        children: [
          SizedBox(height: 20),
          Expanded(
            child: ListView.builder(
              itemCount: normalTasks.length,
              itemBuilder: (context, index) {
                final task = normalTasks[index];
                final profile = task['users'].values.first['profile'];
                final int taskId = task['id'];
                final int userId = profile['id'];
                return ExpansionTile(
                  title: Padding(
                    padding: const EdgeInsets.only(left: 16.0),
                    child: Text(
                      task['cabecera'],
                      style: TextStyle(
                        fontSize: 18,
                        fontFamily: 'Poppins',
                        fontWeight: FontWeight.bold,
                        color: const Color(0xff2d3f69),
                      ),
                    ),
                  ),
                  children: [
                    Padding(
                      padding: const EdgeInsets.only(left: 30.0, top: 8.0, bottom: 8.0),
                      child: Align(
                        alignment: Alignment.centerLeft,
                        child: GestureDetector(
                          onTap: () async {
                            final result = await showDialog(
                              context: context,
                              builder: (BuildContext dialogContext) {
                                return AlertDialog(
                                  title: Text(
                                    'Completar tarea',
                                    textAlign: TextAlign.center,
                                    style: TextStyle(
                                      fontFamily: 'Poppins',
                                      fontWeight: FontWeight.bold,
                                      color: Color(0xff2d3f69),
                                    ),
                                  ),
                                  content: Column(
                                    mainAxisSize: MainAxisSize.min,
                                    crossAxisAlignment: CrossAxisAlignment.start,
                                    children: [
                                      Text('Alumno: ${profile['nombre']} ${profile['apellidos']}', style: TextStyle(fontFamily: 'Poppins')),
                                      Text('Tarea: ${task['cabecera']}', style: TextStyle(fontFamily: 'Poppins')),
                                      Text('Descripción: ${task['cuerpo']}', style: TextStyle(fontFamily: 'Poppins')),
                                    ],
                                  ),
                                  actionsPadding: const EdgeInsets.symmetric(horizontal: 12.0, vertical: 8.0),
                                  actions: [
                                    TextButton(
                                      onPressed: () {
                                        Navigator.of(dialogContext).pop('reject');
                                      },
                                      child: Text(
                                        'Rechazar',
                                        style: TextStyle(
                                          fontFamily: 'Poppins',
                                          color: Colors.red,
                                        ),
                                      ),
                                    ),
                                    ElevatedButton(
                                      onPressed: () async {
                                        final success = await _completeOrRejectTask(taskId, userId);
                                        Navigator.of(dialogContext).pop({'accept': success});
                                      },
                                      style: ElevatedButton.styleFrom(
                                        backgroundColor: const Color(0xff2d3f69),
                                      ),
                                      child: Text(
                                        'Aceptar',
                                        style: TextStyle(
                                          fontFamily: 'Poppins',
                                          color: Colors.white,
                                        ),
                                      ),
                                    ),
                                  ],
                                );
                              },
                            );

                            if (!mounted) return;
                            if (result == 'reject') {
                              await _showRejectReasonDialog(context, taskId, userId);
                            } else if (result is Map && result.containsKey('accept')) {
                              final success = result['accept'] as bool;
                              final snackMsg = success ? 'Tarea completada correctamente' : 'Error al completar la tarea';
                              if (mounted) {
                                ScaffoldMessenger.of(context).showSnackBar(
                                  SnackBar(content: Text(snackMsg)),
                                );
                              }
                            }
                          },
                          child: Text(
                            '${profile['nombre']} ${profile['apellidos']}',
                            style: TextStyle(
                              fontSize: 18,
                              fontFamily: 'Poppins',
                              color: Color(0xff2d3f69),
                            ),
                          ),
                        ),
                      ),
                    ),
                  ],
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}
