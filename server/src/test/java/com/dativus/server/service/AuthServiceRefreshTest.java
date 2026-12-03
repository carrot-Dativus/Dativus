package com.dativus.server.service;

import com.dativus.server.dto.LoginResponse;
import com.dativus.server.entity.RefreshToken;
import com.dativus.server.entity.User;
import com.dativus.server.entity.Workspace;
import com.dativus.server.entity.WorkspaceMember;
import com.dativus.server.repository.RefreshTokenRepository;
import com.dativus.server.repository.UserRepository;
import com.dativus.server.util.JwtUtil;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.test.util.ReflectionTestUtils;

import java.time.LocalDateTime;
import java.util.Optional;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.BDDMockito.given;

@ExtendWith(MockitoExtension.class)
@DisplayName("AuthService.refresh — 재발급 시 현재 워크스페이스 유지")
class AuthServiceRefreshTest {

    @Mock UserRepository userRepository;
    @Mock RefreshTokenRepository refreshTokenRepository;
    @Mock JwtUtil jwtUtil;
    @Mock BCryptPasswordEncoder passwordEncoder;

    @InjectMocks AuthService authService;

    private static final UUID USER_ID    = UUID.fromString("00000000-0000-0000-0000-0000000000a1");
    private static final UUID SANDBOX    = UUID.fromString("00000000-0000-0000-0000-0000000000b1");
    private static final UUID TEAM       = UUID.fromString("00000000-0000-0000-0000-0000000000b2");
    private static final UUID NOT_MINE   = UUID.fromString("00000000-0000-0000-0000-0000000000b3");

    @BeforeEach
    void setUp() {
        User user = new User("tester", "tester@example.com", "hash");
        ReflectionTestUtils.setField(user, "id", USER_ID);
        user.getWorkspaceMembers().add(member(user, SANDBOX, LocalDateTime.now().minusDays(10)));
        user.getWorkspaceMembers().add(member(user, TEAM, LocalDateTime.now().minusDays(1)));

        RefreshToken stored = RefreshToken.builder()
                .token("old-refresh")
                .userId(USER_ID)
                .expiresAt(LocalDateTime.now().plusDays(1))
                .build();

        given(refreshTokenRepository.findByToken("old-refresh")).willReturn(Optional.of(stored));
        given(userRepository.findById(USER_ID)).willReturn(Optional.of(user));
        given(refreshTokenRepository.save(any(RefreshToken.class))).willAnswer(inv -> inv.getArgument(0));
        given(jwtUtil.generateToken(anyString(), anyString())).willReturn("new-access");
    }

    private WorkspaceMember member(User user, UUID wsId, LocalDateTime joinedAt) {
        Workspace ws = new Workspace("ws", "CODE");
        ReflectionTestUtils.setField(ws, "id", wsId);
        WorkspaceMember m = new WorkspaceMember(user, ws, "MEMBER");
        ReflectionTestUtils.setField(m, "joinedAt", joinedAt);
        return m;
    }

    @Test
    @DisplayName("구성원인 워크스페이스를 요청하면 그 워크스페이스로 재발급")
    void keepsRequestedWorkspace() {
        LoginResponse res = authService.refresh("old-refresh", TEAM.toString());
        assertThat(res.getWorkspace_id()).isEqualTo(TEAM.toString());
    }

    @Test
    @DisplayName("요청이 없으면 가장 먼저 가입한 워크스페이스")
    void defaultsToFirstJoined() {
        LoginResponse res = authService.refresh("old-refresh", null);
        assertThat(res.getWorkspace_id()).isEqualTo(SANDBOX.toString());
    }

    @Test
    @DisplayName("구성원이 아닌 워크스페이스를 요청하면 가장 먼저 가입한 워크스페이스로")
    void ignoresNonMemberWorkspace() {
        LoginResponse res = authService.refresh("old-refresh", NOT_MINE.toString());
        assertThat(res.getWorkspace_id()).isEqualTo(SANDBOX.toString());
    }
}
