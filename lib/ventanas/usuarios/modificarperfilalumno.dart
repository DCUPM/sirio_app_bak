import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../../constants/constants.dart' as cst;
import '../../api/hivebox/hive_box_api.dart' as hb;

class ModificarAlumno extends StatefulWidget {
  final Map<String, dynamic> user;

  ModificarAlumno({required this.user});

  @override
  _ModificarAlumnoState createState() => _ModificarAlumnoState();
}

class _ModificarAlumnoState extends State<ModificarAlumno> {
  final _formKey = GlobalKey<FormState>();
  late TextEditingController _emailController;

  @override
  void initState() {
    super.initState();
    _emailController = TextEditingController(text: widget.user['email']);
  }

  @override
  void dispose() {
    _emailController.dispose();
    super.dispose();
  }

  Future<void> _guardarCambios() async {
    if (_formKey.currentState!.validate()) {
      final userId = widget.user['pk'];
      if (userId == null) {
        print('Error: El ID del usuario es nulo.');
        return;
      }

      final uri = '${cst.uriUpdateUser}$userId/';
      final body = jsonEncode({"email": _emailController.text});

      String token = await hb.getFromBox(
          boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }

      try {
        final response = await http.patch(
          Uri.parse(uri),
          headers: {
            'Content-Type': 'application/json',
            cst.authHeader: '${cst.authTokenType} $token'
          },
          body: body,
        );

        if (response.statusCode == 200) {
          showDialog(
            context: context,
            builder: (BuildContext context) {
              return AlertDialog(
                title: Text(
                  'Éxito',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontFamily: 'Poppins',
                    fontWeight: FontWeight.bold,
                    fontSize: 18,
                    color: Color(0xff2d3f69),
                  ),
                ),
                content: Text(
                  'El email se ha modificado correctamente.',
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontFamily: 'Poppins',
                    fontSize: 16,
                    fontWeight: FontWeight.w300,
                    color: Colors.black,
                  ),
                ),
                actions: [
                  TextButton(
                    onPressed: () {
                      Navigator.of(context).pop();
                      Navigator.of(context).pop(true);
                    },
                    child: Text('Aceptar'),
                  ),
                ],
              );
            },
          );
        } else {
          print('Error al actualizar email: ${response.body}');
        }
      } catch (e) {
        print('Error de red: $e');
      }
    }
  }

  Widget _buildTextField(String label, TextEditingController controller) {
    return TextFormField(
      controller: controller,
      style: TextStyle(
        color: Colors.black,
        fontFamily: 'Poppins',
        fontSize: 16,
        fontWeight: FontWeight.w300,
      ),
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(
          fontFamily: 'Poppins',
          color: Color(0xff2d3f69),
          fontSize: 22,
          fontWeight: FontWeight.w400,
        ),
      ),
      validator: (value) {
        if (value == null || value.isEmpty) {
          return 'Por favor, ingrese ${label.toLowerCase()}';
        }
        return null;
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Modificar Alumno',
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
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Form(
          key: _formKey,
          child: ListView(
            children: [
              _buildTextField("Email", _emailController),
              SizedBox(height: 20),
              ElevatedButton(
                onPressed: () {
                  showDialog(
                    context: context,
                    builder: (BuildContext context) {
                      return AlertDialog(
                        title: Text(
                          'Confirmación',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontFamily: 'Poppins',
                            fontSize: 20,
                            fontWeight: FontWeight.bold,
                            color: Color(0xff2d3f69),
                          ),
                        ),
                        content: Text(
                          '¿Está seguro de que quiere modificar el email?',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontFamily: 'Poppins',
                            fontSize: 16,
                            fontWeight: FontWeight.w300,
                            color: Colors.black,
                          ),
                        ),
                        actions: [
                          Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              ElevatedButton(
                                onPressed: () {
                                  Navigator.of(context).pop();
                                  _guardarCambios();
                                },
                                child: Text('Aceptar'),
                                style: ElevatedButton.styleFrom(
                                  backgroundColor: const Color(0xff2d3f69),
                                  foregroundColor: Colors.white,
                                ),
                              ),
                              TextButton(
                                onPressed: () {
                                  Navigator.of(context).pop();
                                },
                                child: Text('Cancelar'),
                              ),
                            ],
                          ),
                        ],
                      );
                    },
                  );
                },
                child: Text('Modificar email'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xff2d3f69),
                  foregroundColor: Colors.white,
                ),
              ),
              SizedBox(height: 20),
              ElevatedButton(
                onPressed: () {
                  showDialog(
                    context: context,
                    builder: (BuildContext dialogContext) {
                      final _currentPasswordController = TextEditingController();
                      final _newPasswordController = TextEditingController();
                      final _confirmPasswordController = TextEditingController();

                      Future<void> _guardarNuevaContrasena() async {
                        final newPass = _newPasswordController.text.trim();
                        final confirmPass = _confirmPasswordController.text.trim();

                        // Validación local básica
                        if (newPass.isEmpty || confirmPass.isEmpty) {
                          showDialog(
                            context: context,
                            builder: (_) {
                              return AlertDialog(
                                title: Text(
                                  'Error',
                                  textAlign: TextAlign.center,
                                  style: TextStyle(
                                    fontFamily: 'Poppins',
                                    fontWeight: FontWeight.bold,
                                    fontSize: 18,
                                    color: Color(0xff2d3f69),
                                  ),
                                ),
                                content: Text(
                                  'Las contraseñas no pueden estar vacías.',
                                  textAlign: TextAlign.center,
                                  style: TextStyle(
                                    fontFamily: 'Poppins',
                                    fontSize: 16,
                                    fontWeight: FontWeight.w300,
                                    color: Colors.black,
                                  ),
                                ),
                                actions: [
                                  TextButton(
                                    onPressed: () => Navigator.of(context).pop(),
                                    child: Text('Aceptar'),
                                  ),
                                ],
                              );
                            },
                          );
                          return;
                        }

                        if (newPass != confirmPass) {
                          showDialog(
                            context: context,
                            builder: (_) {
                              return AlertDialog(
                                title: Text(
                                  'Error',
                                  textAlign: TextAlign.center,
                                  style: TextStyle(
                                    fontFamily: 'Poppins',
                                    fontWeight: FontWeight.bold,
                                    fontSize: 18,
                                    color: Color(0xff2d3f69),
                                  ),
                                ),
                                content: Text(
                                  'Las contraseñas no coinciden.',
                                  textAlign: TextAlign.center,
                                  style: TextStyle(
                                    fontFamily: 'Poppins',
                                    fontSize: 16,
                                    fontWeight: FontWeight.w300,
                                    color: Colors.black,
                                  ),
                                ),
                                actions: [
                                  TextButton(
                                    onPressed: () => Navigator.of(context).pop(),
                                    child: Text('Aceptar'),
                                  ),
                                ],
                              );
                            },
                          );
                          return;
                        }

                        final userId = widget.user['pk'];
                        if (userId == null) {
                          showDialog(
                            context: context,
                            builder: (_) {
                              return AlertDialog(
                                title: Text(
                                  'Error',
                                  textAlign: TextAlign.center,
                                  style: TextStyle(
                                    fontFamily: 'Poppins',
                                    fontWeight: FontWeight.bold,
                                    fontSize: 18,
                                    color: Color(0xff2d3f69),
                                  ),
                                ),
                                content: Text(
                                  'ID de usuario inválido.',
                                  textAlign: TextAlign.center,
                                  style: TextStyle(
                                    fontFamily: 'Poppins',
                                    fontSize: 16,
                                    fontWeight: FontWeight.w300,
                                    color: Colors.black,
                                  ),
                                ),
                                actions: [
                                  TextButton(
                                    onPressed: () => Navigator.of(context).pop(),
                                    child: Text('Aceptar'),
                                  ),
                                ],
                              );
                            },
                          );
                          return;
                        }

                        final uri = '${cst.uriUpdateUser}$userId/';

                        final username = widget.user['username'] ?? '';
                        final email = widget.user['email'] ?? '';

                        final body = jsonEncode({
                          'username': username,
                          'email': email,
                          'password1': newPass,
                          'password2': confirmPass,
                        });

                        String token = await hb.getFromBox(
                            boxName: cst.tokenBoxName, key: cst.accessKey);
                        if (token.isEmpty) {
                          showDialog(
                            context: context,
                            builder: (_) {
                              return AlertDialog(
                                title: Text(
                                  'Error',
                                  textAlign: TextAlign.center,
                                  style: TextStyle(
                                    fontFamily: 'Poppins',
                                    fontWeight: FontWeight.bold,
                                    fontSize: 18,
                                    color: Color(0xff2d3f69),
                                  ),
                                ),
                                content: Text(
                                  'Token de acceso no disponible.',
                                  textAlign: TextAlign.center,
                                  style: TextStyle(
                                    fontFamily: 'Poppins',
                                    fontSize: 16,
                                    fontWeight: FontWeight.w300,
                                    color: Colors.black,
                                  ),
                                ),
                                actions: [
                                  TextButton(
                                    onPressed: () => Navigator.of(context).pop(),
                                    child: Text('Aceptar'),
                                  ),
                                ],
                              );
                            },
                          );
                          return;
                        }

                        try {
                          final response = await http.patch(
                            Uri.parse(uri),
                            headers: {
                              'Content-Type': 'application/json',
                              cst.authHeader: '${cst.authTokenType} $token',
                            },
                            body: body,
                          );

                          Map<String, dynamic>? respBody;
                          try {
                            respBody = jsonDecode(response.body);
                          } catch (_) {
                            respBody = null;
                          }

                          if (response.statusCode == 200) {
                            showDialog(
                              context: context,
                              builder: (_) {
                                return AlertDialog(
                                  title: Text(
                                    'Éxito',
                                    textAlign: TextAlign.center,
                                    style: TextStyle(
                                      fontFamily: 'Poppins',
                                      fontWeight: FontWeight.bold,
                                      fontSize: 18,
                                      color: Color(0xff2d3f69),
                                    ),
                                  ),
                                  content: Text(
                                    'La contraseña se ha modificado correctamente.',
                                    textAlign: TextAlign.center,
                                    style: TextStyle(
                                      fontFamily: 'Poppins',
                                      fontSize: 16,
                                      fontWeight: FontWeight.w300,
                                      color: Colors.black,
                                    ),
                                  ),
                                  actions: [
                                    TextButton(
                                      onPressed: () => Navigator.of(context).pop(),
                                      child: Text('Aceptar'),
                                    ),
                                  ],
                                );
                              },
                            );
                          } else if (respBody != null && respBody.containsKey('error')) {
                            showDialog(
                              context: context,
                              builder: (_) {
                                return AlertDialog(
                                  title: Text(
                                    'Error',
                                    textAlign: TextAlign.center,
                                    style: TextStyle(
                                      fontFamily: 'Poppins',
                                      fontWeight: FontWeight.bold,
                                      fontSize: 18,
                                      color: Color(0xff2d3f69),
                                    ),
                                  ),
                                  content: Text(
                                    respBody!['error'].toString(),
                                    textAlign: TextAlign.center,
                                    style: TextStyle(
                                      fontFamily: 'Poppins',
                                      fontSize: 16,
                                      fontWeight: FontWeight.w300,
                                      color: Colors.black,
                                    ),
                                  ),
                                  actions: [
                                    TextButton(
                                      onPressed: () => Navigator.of(context).pop(),
                                      child: Text('Aceptar'),
                                    ),
                                  ],
                                );
                              },
                            );
                          } else {
                            showDialog(
                              context: context,
                              builder: (_) {
                                return AlertDialog(
                                  title: Text(
                                    'Error',
                                    textAlign: TextAlign.center,
                                    style: TextStyle(
                                      fontFamily: 'Poppins',
                                      fontWeight: FontWeight.bold,
                                      fontSize: 18,
                                      color: Color(0xff2d3f69),
                                    ),
                                  ),
                                  content: Text(
                                    'Error al actualizar contraseña. Código: ${response.statusCode}',
                                    textAlign: TextAlign.center,
                                    style: TextStyle(
                                      fontFamily: 'Poppins',
                                      fontSize: 16,
                                      fontWeight: FontWeight.w300,
                                      color: Colors.black,
                                    ),
                                  ),
                                  actions: [
                                    TextButton(
                                      onPressed: () => Navigator.of(context).pop(),
                                      child: Text('Aceptar'),
                                    ),
                                  ],
                                );
                              },
                            );
                          }
                        } catch (e) {
                          showDialog(
                            context: context,
                            builder: (_) {
                              return AlertDialog(
                                title: Text(
                                  'Error de red',
                                  textAlign: TextAlign.center,
                                  style: TextStyle(
                                    fontFamily: 'Poppins',
                                    fontWeight: FontWeight.bold,
                                    fontSize: 18,
                                    color: Color(0xff2d3f69),
                                  ),
                                ),
                                content: Text(
                                  'No se pudo conectar al servidor: $e',
                                  textAlign: TextAlign.center,
                                  style: TextStyle(
                                    fontFamily: 'Poppins',
                                    fontSize: 16,
                                    fontWeight: FontWeight.w300,
                                    color: Colors.black,
                                  ),
                                ),
                                actions: [
                                  TextButton(
                                    onPressed: () => Navigator.of(context).pop(),
                                    child: Text('Aceptar'),
                                  ),
                                ],
                              );
                            },
                          );
                        }
                      }

                      return AlertDialog(
                        title: Text(
                          'Modificar contraseña',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontFamily: 'Poppins',
                            fontWeight: FontWeight.bold,
                            fontSize: 18,
                            color: Color(0xff2d3f69),
                          ),
                        ),
                        content: SingleChildScrollView(
                          child: Form(
                            child: Column(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                Padding(
                                  padding: const EdgeInsets.symmetric(vertical: 8.0),
                                  child: TextFormField(
                                    controller: _currentPasswordController,
                                    obscureText: true,
                                    style: TextStyle(
                                      color: Colors.black,
                                      fontFamily: 'Poppins',
                                      fontSize: 16,
                                      fontWeight: FontWeight.w300,
                                    ),
                                    decoration: InputDecoration(
                                      labelText: 'Contraseña actual',
                                      labelStyle: TextStyle(
                                        fontFamily: 'Poppins',
                                        color: Color(0xff2d3f69),
                                        fontSize: 16,
                                        fontWeight: FontWeight.w400,
                                      ),
                                    ),
                                  ),
                                ),
                                Padding(
                                  padding: const EdgeInsets.symmetric(vertical: 8.0),
                                  child: TextFormField(
                                    controller: _newPasswordController,
                                    obscureText: true,
                                    style: TextStyle(
                                      color: Colors.black,
                                      fontFamily: 'Poppins',
                                      fontSize: 16,
                                      fontWeight: FontWeight.w300,
                                    ),
                                    decoration: InputDecoration(
                                      labelText: 'Nueva contraseña',
                                      labelStyle: TextStyle(
                                        fontFamily: 'Poppins',
                                        color: Color(0xff2d3f69),
                                        fontSize: 16,
                                        fontWeight: FontWeight.w400,
                                      ),
                                    ),
                                  ),
                                ),
                                Padding(
                                  padding: const EdgeInsets.symmetric(vertical: 8.0),
                                  child: TextFormField(
                                    controller: _confirmPasswordController,
                                    obscureText: true,
                                    style: TextStyle(
                                      color: Colors.black,
                                      fontFamily: 'Poppins',
                                      fontSize: 16,
                                      fontWeight: FontWeight.w300,
                                    ),
                                    decoration: InputDecoration(
                                      labelText: 'Confirma contraseña',
                                      labelStyle: TextStyle(
                                        fontFamily: 'Poppins',
                                        color: Color(0xff2d3f69),
                                        fontSize: 16,
                                        fontWeight: FontWeight.w400,
                                      ),
                                    ),
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ),
                        actions: [
                          Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              ElevatedButton(
                                onPressed: () {
                                  Navigator.of(dialogContext).pop();
                                  showDialog(
                                    context: context,
                                    builder: (BuildContext confirmContext) {
                                      return AlertDialog(
                                        title: Text(
                                          'Confirmación',
                                          textAlign: TextAlign.center,
                                          style: TextStyle(
                                            fontFamily: 'Poppins',
                                            fontSize: 20,
                                            fontWeight: FontWeight.bold,
                                            color: Color(0xff2d3f69),
                                          ),
                                        ),
                                        content: Text(
                                          '¿Está seguro de que desea modificar la contraseña?',
                                          textAlign: TextAlign.center,
                                          style: TextStyle(
                                            fontFamily: 'Poppins',
                                            fontSize: 16,
                                            fontWeight: FontWeight.w300,
                                            color: Colors.black,
                                          ),
                                        ),
                                        actions: [
                                          Row(
                                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                            children: [
                                              ElevatedButton(
                                                onPressed: () async {
                                                  Navigator.of(confirmContext).pop(); // cerrar confirm
                                                  await _guardarNuevaContrasena();
                                                },
                                                child: Text('Confirmar'),
                                                style: ElevatedButton.styleFrom(
                                                  backgroundColor: const Color(0xff2d3f69),
                                                  foregroundColor: Colors.white,
                                                ),
                                              ),
                                              TextButton(
                                                onPressed: () {
                                                  Navigator.of(confirmContext).pop();
                                                },
                                                child: Text('Cancelar'),
                                              ),
                                            ],
                                          ),
                                        ],
                                      );
                                    },
                                  );
                                },
                                child: Text('Guardar'),
                                style: ElevatedButton.styleFrom(
                                  backgroundColor: const Color(0xff2d3f69),
                                  foregroundColor: Colors.white,
                                ),
                              ),
                              TextButton(
                                onPressed: () {
                                  Navigator.of(dialogContext).pop();
                                },
                                child: Text('Cancelar'),
                              ),
                            ],
                          ),
                        ],
                      );
                    },
                  );
                },
                child: Text('Modificar Contraseña'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xff2d3f69),
                  foregroundColor: Colors.white,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}